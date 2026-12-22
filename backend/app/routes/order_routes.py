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

    phone = phone.strip()

    if not phone.isdigit() or not 10 <= len(phone) <= 15:
        return jsonify({
            "success": False,
            "error": "Enter a valid phone number."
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
        current_app.config["ORDER_SERVICE"].create_order(order)
    except RuntimeError:
        return jsonify({
            "success": False,
            "error": "Unable to place order. Please try again."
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
