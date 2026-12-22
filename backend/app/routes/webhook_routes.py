import json
import hashlib
from datetime import datetime, timezone
from uuid import uuid4
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request

webhook_bp = Blueprint("webhook", __name__, url_prefix="/webhook")

COUPONS = {
    "SAVE10": 10,
    "WELCOME5": 5
}


def get_cart_file():
    return Path(current_app.root_path) / "data" / "dialogflow_carts.json"


def load_carts():
    path = get_cart_file()
    path.parent.mkdir(parents=True, exist_ok=True)

    if not path.exists():
        return {}

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        raise RuntimeError("Unable to load carts.")


def save_carts(carts):
    path = get_cart_file()

    with path.open("w", encoding="utf-8") as file:
        json.dump(carts, file, indent=4)


def get_session_key(data):
    session_id = data.get("session")

    if not session_id:
        return None

    return hashlib.sha256(session_id.encode()).hexdigest()


def find_product(service, name):
    name = str(name).strip()
    products = service.get_all_products()

    exact = [
        p for p in products
        if p["name"].lower() == name.lower()
    ]

    if exact:
        return exact

    categories = {
        "laptops": "Laptop",
        "laptop": "Laptop",
        "mobiles": "Mobile",
        "mobile": "Mobile",
        "phones": "Mobile",
        "headphones": "Headphones",
        "earbuds": "Earbuds",
        "accessories": "Accessories"
    }

    category = categories.get(name.lower())

    if category:
        return service.search_products("", category)

    return service.search_products(name)


def cart_summary(cart, service, coupon=None):
    items = []
    subtotal = 0

    for product_id, quantity in cart.items():
        product = service.get_product(product_id)

        if product:
            total = product["price"] * quantity
            subtotal += total

            items.append({
                "name": product["name"],
                "quantity": quantity,
                "price": product["price"],
                "subtotal": total
            })

    discount_percent = COUPONS.get(coupon, 0)
    discount = round(subtotal * discount_percent / 100)

    return {
        "items": items,
        "subtotal": subtotal,
        "coupon": coupon,
        "discount": discount,
        "total_price": subtotal - discount
    }


@webhook_bp.post("/")
def dialogflow_webhook():
    data = request.get_json(silent=True) or {}
    query_result = data.get("queryResult", {})

    intent = query_result.get("intent", {}).get("displayName", "")
    parameters = query_result.get("parameters", {})

    product_service = current_app.config["PRODUCT_SERVICE"]
    order_service = current_app.config["ORDER_SERVICE"]

    if intent == "Track_Order":
        order_id = parameters.get("order_id")

        if not order_id:
            return jsonify({
                "fulfillmentText": "Please provide your complete Order ID."
            })

        order_id = "".join(str(order_id).split()).upper()

        try:
            order = order_service.get_order(order_id)

            if not order:
                return jsonify({
                    "fulfillmentText": f"Order {order_id} was not found."
                })

            return jsonify({
                "fulfillmentText": (
                    f"Your order {order['order_id']} status is "
                    f"{order['status']}."
                )
            })

        except RuntimeError:
            return jsonify({
                "fulfillmentText": "Unable to track your order right now."
            })

    elif intent == "Product_Search":
        name = parameters.get("product_name", "")
        search_name = str(name).lower()

        try:
            category = None

            if "laptop" in search_name:
                category = "Laptop"
            elif "mobile" in search_name or "phone" in search_name:
                category = "Mobile"

            products = product_service.search_products(
                query="" if category else str(name),
                category=category
            )

            if not products:
                return jsonify({
                    "fulfillmentText": f"No products found for {name}."
                })

            results = [
                f"{p['name']} - Price: {p['price']}"
                for p in products[:5]
            ]

            return jsonify({
                "fulfillmentText": "Available products: " + "; ".join(results)
            })

        except RuntimeError:
            return jsonify({
                "fulfillmentText": "Unable to search products."
            })

    elif intent == "Product_Recommendation":
        name = parameters.get("product_name", "")
        budget = parameters.get("budget")

        if budget is None:
            return jsonify({
                "fulfillmentText": "Please provide your budget."
            })

        try:
            budget = float(budget)

            categories = {
                "laptops": "Laptop",
                "laptop": "Laptop",
                "mobiles": "Mobile",
                "mobile": "Mobile",
                "mobile phone": "Mobile",
                "mobile phones": "Mobile",
                "phone": "Mobile",
                "phones": "Mobile"
            }

            category = categories.get(str(name).lower())

            products = product_service.search_products(
                query="" if category else str(name),
                category=category,
                max_price=budget
            )

            if not products:
                return jsonify({
                    "fulfillmentText": "No matching products found within your budget."
                })

            results = [
                f"{p['name']} - Price: {p['price']}"
                for p in products[:5]
            ]

            return jsonify({
                "fulfillmentText": "Recommended products: " + "; ".join(results)
            })

        except (ValueError, RuntimeError):
            return jsonify({
                "fulfillmentText": "Unable to recommend products."
            })

    elif intent == "Product_Comparison":
        name1 = parameters.get("product_1")
        name2 = parameters.get("product_2")

        if not name1 or not name2:
            return jsonify({
                "fulfillmentText": "Please provide both product names."
            })

        try:
            first = product_service.search_products(str(name1))
            second = product_service.search_products(str(name2))

            if not first or not second:
                return jsonify({
                    "fulfillmentText": "One or both products could not be found."
                })

            p1, p2 = first[0], second[0]

            return jsonify({
                "fulfillmentText": (
                    f"{p1['name']}: Price {p1['price']}, Stock {p1['stock']}. "
                    f"{p2['name']}: Price {p2['price']}, Stock {p2['stock']}."
                )
            })

        except RuntimeError:
            return jsonify({
                "fulfillmentText": "Unable to compare products."
            })

    # Cart intents use the Dialogflow session ID.
    session_key = get_session_key(data)

    if intent in (
        "Add_To_Cart",
        "Remove_From_Cart",
        "View_Cart",
        "Apply_Coupon"
    ):
        if not session_key:
            return jsonify({
                "fulfillmentText": "Please start a new shopping session."
            })

        try:
            carts = load_carts()

            user_cart = carts.setdefault(
                session_key,
                {"items": {}, "coupon": None}
            )

            cart = user_cart["items"]

            if intent == "Add_To_Cart":
                name = parameters.get("product_name", "")
                quantity = parameters.get("quantity", 1)

                try:
                    quantity = int(float(quantity))
                    if quantity <= 0:
                        raise ValueError
                except (ValueError, TypeError):
                    return jsonify({
                        "fulfillmentText": "Please provide a valid quantity."
                    })

                products = find_product(product_service, name)

                if not products:
                    return jsonify({
                        "fulfillmentText": f"Product {name} was not found."
                    })

                if len(products) > 1:
                    names = ", ".join(p["name"] for p in products[:5])
                    return jsonify({
                        "fulfillmentText": (
                            f"Multiple products found: {names}. "
                            "Please specify the exact product name."
                        )
                    })

                product = products[0]
                product_id = product["id"]
                new_quantity = cart.get(product_id, 0) + quantity

                if new_quantity > product["stock"]:
                    return jsonify({
                        "fulfillmentText": "Insufficient stock available."
                    })

                cart[product_id] = new_quantity
                save_carts(carts)

                return jsonify({
                    "fulfillmentText": (
                        f"{quantity} {product['name']} added to your cart."
                    )
                })

            elif intent == "Remove_From_Cart":
                name = parameters.get("product_name", "")
                quantity = parameters.get("quantity", 1)

                try:
                    quantity = int(float(quantity))
                    if quantity <= 0:
                        raise ValueError
                except (ValueError, TypeError):
                    return jsonify({
                        "fulfillmentText": "Please provide a valid quantity."
                    })

                products = find_product(product_service, name)

                if len(products) != 1:
                    return jsonify({
                        "fulfillmentText": "Please specify the exact product to remove."
                    })

                product_id = products[0]["id"]

                if product_id not in cart:
                    return jsonify({
                        "fulfillmentText": "This product is not in your cart."
                    })

                remaining = cart[product_id] - quantity

                if remaining > 0:
                    cart[product_id] = remaining
                else:
                    del cart[product_id]

                save_carts(carts)

                return jsonify({
                    "fulfillmentText": (
                        f"{products[0]['name']} quantity updated in your cart."
                    )
                })

            elif intent == "View_Cart":
                summary = cart_summary(
                    cart, product_service, user_cart.get("coupon")
                )

                if not summary["items"]:
                    return jsonify({
                        "fulfillmentText": "Your cart is empty."
                    })

                details = [
                    f"{item['name']} x {item['quantity']}"
                    for item in summary["items"]
                ]

                return jsonify({
                    "fulfillmentText": (
                        "Your cart: " + ", ".join(details) +
                        f". Total: {summary['total_price']}."
                    )
                })

            elif intent == "Apply_Coupon":
                code = parameters.get("coupon_code", "")
                code = str(code).strip().upper()

                if code not in COUPONS:
                    return jsonify({
                        "fulfillmentText": "Invalid coupon code."
                    })

                if not cart:
                    return jsonify({
                        "fulfillmentText": "Add products to your cart first."
                    })

                user_cart["coupon"] = code
                save_carts(carts)

                return jsonify({
                    "fulfillmentText": (
                        f"Coupon {code} applied successfully. "
                        f"You received {COUPONS[code]}% discount."
                    )
                })

        except (RuntimeError, OSError):
            return jsonify({
                "fulfillmentText": "Unable to process your cart right now."
            })

    elif intent == "Checkout":
        session_key = get_session_key(data)

        if not session_key:
            return jsonify({
                "fulfillmentText": "Please start a shopping session first."
            })

        name = parameters.get("customer_name") or parameters.get("name")
        phone = parameters.get("phone_number")
        address = parameters.get("address")

        if not name or not phone or not address:
            return jsonify({
                "fulfillmentText": (
                    "To complete checkout, please provide your name, "
                    "phone number and delivery address."
                )
            })

        phone = str(phone).strip()

        if not phone.isdigit() or not 10 <= len(phone) <= 15:
            return jsonify({
                "fulfillmentText": "Please provide a valid phone number."
            })

        try:
            carts = load_carts()
            user_cart = carts.get(session_key, {"items": {}, "coupon": None})
            cart = user_cart["items"]

            if not cart:
                return jsonify({
                    "fulfillmentText": "Your cart is empty. Add products first."
                })

            items = []
            subtotal = 0

            for product_id, quantity in cart.items():
                product = product_service.get_product(product_id)

                if product is None or quantity > product["stock"]:
                    return jsonify({
                        "fulfillmentText": "A product is unavailable or has insufficient stock."
                    })

                item_total = product["price"] * quantity
                subtotal += item_total

                items.append({
                    "product_id": product_id,
                    "name": product["name"],
                    "price": product["price"],
                    "quantity": quantity,
                    "subtotal": item_total
                })

            coupon = user_cart.get("coupon")
            discount_percent = COUPONS.get(coupon, 0)
            discount = round(subtotal * discount_percent / 100)

            order = {
                "order_id": "ORD-" + uuid4().hex[:10].upper(),
                "customer": {
                    "name": str(name).strip(),
                    "phone": phone,
                    "address": str(address).strip()
                },
                "items": items,
                "subtotal": subtotal,
                "coupon": coupon,
                "discount": discount,
                "total_price": subtotal - discount,
                "status": "Placed",
                "created_at": datetime.now(timezone.utc).isoformat()
            }

            order_service.create_order(order)

            carts.pop(session_key, None)
            save_carts(carts)

            return jsonify({
                "fulfillmentText": (
                    f"Your order has been placed successfully. "
                    f"Your Order ID is {order['order_id']}. "
                    f"Total amount: {order['total_price']}."
                )
            })

        except (RuntimeError, OSError):
            return jsonify({
                "fulfillmentText": "Unable to complete checkout right now."
            })

    elif intent == "Cancel_Order":
        order_id = parameters.get("order_id")
        phone = parameters.get("phone_number")

        if not order_id or not phone:
            return jsonify({
                "fulfillmentText": "Please provide your Order ID and registered phone number."
            })

        order_id = "".join(str(order_id).split()).upper()
        phone = "".join(char for char in str(phone) if char.isdigit())

        try:
            order = order_service.get_order(order_id)

            if order is None:
                return jsonify({
                    "fulfillmentText": "Order not found. Please check your Order ID."
                })

            registered_phone = "".join(
                char for char in order["customer"]["phone"] if char.isdigit()
            )

            if phone != registered_phone:
                return jsonify({
                    "fulfillmentText": "Phone verification failed. Please use your registered phone number."
                })

            if order["status"] != "Placed":
                return jsonify({
                    "fulfillmentText": "Only placed orders can be cancelled."
                })

            order_service.update_order_status(order_id, "Cancelled")

            return jsonify({
                "fulfillmentText": f"Order {order_id} has been cancelled successfully."
            })

        except RuntimeError:
            return jsonify({
                "fulfillmentText": "Unable to cancel your order right now."
            })

    return jsonify({
        "fulfillmentText": "I received your request."
    })
