from datetime import datetime, timezone
from uuid import uuid4

from flask import Blueprint, current_app, jsonify, request, session

order_bp = Blueprint("orders", __name__, url_prefix="/api/orders")

COUPONS = {
    "SAVE10": 10,
    "WELCOME5": 5
}


@order_bp.post("/checkout")
def checkout():
    data = request.get_json(silent=True) or {}

    name = data.get("name")
    phone = data.get("phone")
    address = data.get("address")

    if not all(
        isinstance(value, str) and value.strip()
        for value in (name, phone, address)
    ):
        return jsonify({
            "success": False,
            "error": "Name, phone and address are required."
        }), 400

    name = name.strip()
    phone = phone.strip()
    address = address.strip()

    import re

    # Name validation
    if not re.fullmatch(r"[A-Za-z][A-Za-z .'-]{1,99}", name):
        return jsonify({
            "success": False,
            "error": "Enter a proper name using letters only."
        }), 400

    name_letters = re.sub(r"[^A-Za-z]", "", name).lower()
    name_words = re.findall(r"[A-Za-z]+", name)

    if (
        len(name_letters) < 2
        or len(set(name_letters)) == 1
        or any(
            len(word) >= 4 and (
                max(word.lower().count(char) for char in set(word.lower())) > len(word) * 0.5
                or any(
                    len(word) > size
                    and len(word) % size == 0
                    and word.lower() == word.lower()[:size] * (len(word) // size)
                    for size in (1, 2)
                )
            )
            for word in name_words
        )
    ):
        return jsonify({
            "success": False,
            "error": "Please enter your real name, not repeated characters."
        }), 400

    # Pakistani mobile number validation
    if phone.startswith("+92"):
        phone = "0" + phone[3:]
    elif phone.startswith("92"):
        phone = "0" + phone[2:]

    if not re.fullmatch(r"03[0-9]{9}", phone) or len(set(phone[2:])) == 1:
        return jsonify({
            "success": False,
            "error": "Enter a valid Pakistani mobile number, e.g. 03001234567."
        }), 400

    # Address validation
    if len(address) < 10 or len(address) > 500:
        return jsonify({
            "success": False,
            "error": "Address must be between 10 and 500 characters."
        }), 400

    address_words = re.findall(r"[A-Za-z]+", address)
    address_letters = re.sub(r"[^A-Za-z]", "", address).lower()

    if (
        len(set(address_letters)) < 2
        or len(address_letters) < 5
        or any(len(word) >= 5 and len(set(word.lower())) == 1 for word in address_words)
        or not re.search(r"[0-9]", address)
    ):
        return jsonify({
            "success": False,
            "error": "Please enter a proper delivery address with street, area and city details."
        }), 400
    cart = session.get("cart", {})

    if not cart:
        return jsonify({
            "success": False,
            "error": "Your cart is empty."
        }), 400

    product_service = current_app.config["PRODUCT_SERVICE"]
    items = []
    subtotal = 0

    for product_id, quantity in cart.items():
        product = product_service.get_product(product_id)

        if product is None:
            return jsonify({
                "success": False,
                "error": "A product in your cart no longer exists."
            }), 400

        if quantity > product["stock"]:
            return jsonify({
                "success": False,
                "error": f"Insufficient stock for {product['name']}."
            }), 400

        item_total = product["price"] * quantity
        subtotal += item_total

        items.append({
            "product_id": product_id,
            "name": product["name"],
            "price": product["price"],
            "quantity": quantity,
            "subtotal": item_total
        })

    coupon = session.get("coupon")
    discount_percent = COUPONS.get(coupon, 0)
    discount = round(subtotal * discount_percent / 100)

    order = {
        "order_id": "ORD-" + uuid4().hex[:10].upper(),
        "customer": {
            "name": name.strip(),
            "phone": phone,
            "address": address.strip()
        },
        "items": items,
        "subtotal": subtotal,
        "coupon": coupon,
        "discount": discount,
        "total_price": subtotal - discount,
        "status": "Placed",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    try:
        product_service.update_stock_for_order(items)

        try:
            current_app.config["ORDER_SERVICE"].create_order(order)
        except RuntimeError:
            product_service.update_stock_for_order(items, restore=True)
            raise

    except RuntimeError:
        return jsonify({
            "success": False,
            "error": "Unable to place order or update stock. Please try again."
        }), 500

    session.pop("cart", None)
    session.pop("coupon", None)

    return jsonify({
        "success": True,
        "message": "Order placed successfully.",
        "order": order
    }), 201


@order_bp.get("/")
def order_history():
    try:
        orders = current_app.config["ORDER_SERVICE"].get_orders()
        return jsonify({"success": True, "orders": orders})
    except RuntimeError:
        return jsonify({
            "success": False,
            "error": "Unable to retrieve orders."
        }), 500


@order_bp.get("/<order_id>")
def order_details(order_id):
    try:
        order = current_app.config["ORDER_SERVICE"].get_order(order_id)
    except RuntimeError:
        return jsonify({
            "success": False,
            "error": "Unable to retrieve order."
        }), 500

    if order is None:
        return jsonify({
            "success": False,
            "error": "Order not found."
        }), 404

    return jsonify({"success": True, "order": order})


@order_bp.get("/tracking/<order_id>")
def track_order(order_id):
    try:
        order = current_app.config["ORDER_SERVICE"].get_order(order_id)
    except RuntimeError:
        return jsonify({
            "success": False,
            "error": "Unable to retrieve order."
        }), 500

    if order is None:
        return jsonify({
            "success": False,
            "error": "Order not found."
        }), 404

    return jsonify({
        "success": True,
        "tracking": {
            "order_id": order["order_id"],
            "status": order["status"],
            "created_at": order["created_at"]
        }
    })


@order_bp.post("/<order_id>/cancel")
def cancel_order(order_id):
    data = request.get_json(silent=True) or {}
    last_four = data.get("phone_last4")

    if not isinstance(last_four, str) or not (
        len(last_four) == 4 and last_four.isdigit()
    ):
        return jsonify({
            "success": False,
            "error": "Enter the last four digits of your registered phone number."
        }), 400

    service = current_app.config["ORDER_SERVICE"]

    try:
        order = service.get_order(order_id)

        if order is None:
            return jsonify({
                "success": False,
                "error": "Order not found."
            }), 404

        if order["customer"]["phone"][-4:] != last_four:
            return jsonify({
                "success": False,
                "error": "Phone verification failed."
            }), 403

        if order["status"] != "Placed":
            return jsonify({
                "success": False,
                "error": "Only placed orders can be cancelled."
            }), 400

        updated_order = service.update_order_status(
            order_id, "Cancelled"
        )

        return jsonify({
            "success": True,
            "message": "Order cancelled successfully.",
            "order": updated_order
        })

    except RuntimeError:
        return jsonify({
            "success": False,
            "error": "Unable to cancel order. Please try again."
        }), 500
