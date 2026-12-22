from flask import Blueprint, current_app, jsonify, request, session

cart_bp = Blueprint("cart", __name__, url_prefix="/api/cart")

COUPONS = {
    "SAVE10": 10,
    "WELCOME5": 5
}


def build_cart():
    service = current_app.config["PRODUCT_SERVICE"]
    cart = session.get("cart", {})
    items = []
    subtotal = 0

    for product_id, quantity in cart.items():
        product = service.get_product(product_id)

        if product:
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
    payable = subtotal - discount

    return {
        "items": items,
        "total_items": sum(cart.values()),
        "subtotal": subtotal,
        "coupon": coupon,
        "discount_percent": discount_percent,
        "discount": discount,
        "total_price": payable
    }


@cart_bp.get("/")
def view_cart():
    return jsonify({"success": True, "cart": build_cart()})


@cart_bp.post("/items")
def add_to_cart():
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id")
    quantity = data.get("quantity", 1)

    if not isinstance(product_id, str) or not product_id.strip():
        return jsonify({"success": False, "error": "Valid product ID is required."}), 400

    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        return jsonify({"success": False, "error": "Quantity must be a positive integer."}), 400

    service = current_app.config["PRODUCT_SERVICE"]
    product = service.get_product(product_id)

    if product is None:
        return jsonify({"success": False, "error": "Product not found."}), 404

    cart = session.setdefault("cart", {})
    new_quantity = cart.get(product_id, 0) + quantity

    if new_quantity > product["stock"]:
        return jsonify({"success": False, "error": "Insufficient stock."}), 400

    cart[product_id] = new_quantity
    session.modified = True

    return jsonify({"success": True, "cart": build_cart()}), 201


@cart_bp.patch("/items/<product_id>")
def update_cart_item(product_id):
    data = request.get_json(silent=True) or {}
    quantity = data.get("quantity")

    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        return jsonify({"success": False, "error": "Quantity must be a positive integer."}), 400

    service = current_app.config["PRODUCT_SERVICE"]
    product = service.get_product(product_id)
    cart = session.get("cart", {})

    if product is None:
        return jsonify({"success": False, "error": "Product not found."}), 404

    if product_id not in cart:
        return jsonify({"success": False, "error": "Item is not in cart."}), 404

    if quantity > product["stock"]:
        return jsonify({"success": False, "error": "Insufficient stock."}), 400

    cart[product_id] = quantity
    session.modified = True

    return jsonify({"success": True, "cart": build_cart()})


@cart_bp.delete("/items/<product_id>")
def remove_cart_item(product_id):
    cart = session.get("cart", {})

    if product_id not in cart:
        return jsonify({"success": False, "error": "Item is not in cart."}), 404

    del cart[product_id]
    session.modified = True

    return jsonify({"success": True, "cart": build_cart()})


@cart_bp.post("/coupon")
def apply_coupon():
    data = request.get_json(silent=True) or {}
    code = data.get("code")

    if not isinstance(code, str) or not code.strip():
        return jsonify({"success": False, "error": "Coupon code is required."}), 400

    code = code.strip().upper()

    if code not in COUPONS:
        return jsonify({"success": False, "error": "Invalid coupon code."}), 400

    if not session.get("cart"):
        return jsonify({"success": False, "error": "Add products to cart before applying a coupon."}), 400

    session["coupon"] = code
    session.modified = True

    return jsonify({"success": True, "message": "Coupon applied successfully.", "cart": build_cart()})


@cart_bp.delete("/coupon")
def remove_coupon():
    session.pop("coupon", None)
    session.modified = True

    return jsonify({"success": True, "message": "Coupon removed.", "cart": build_cart()})
