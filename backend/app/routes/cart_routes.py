from flask import Blueprint, current_app, jsonify, request, session

cart_bp = Blueprint("cart", __name__, url_prefix="/api/cart")


def build_cart():
    service = current_app.config["PRODUCT_SERVICE"]
    cart = session.get("cart", {})
    items = []
    total = 0

    for product_id, quantity in cart.items():
        product = service.get_product(product_id)
        if product:
            subtotal = product["price"] * quantity
            total += subtotal
            items.append({
                "product_id": product_id,
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity,
                "subtotal": subtotal
            })

    return {
        "items": items,
        "total_items": sum(cart.values()),
        "total_price": total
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

    if product is None:
        return jsonify({"success": False, "error": "Product not found."}), 404

    cart = session.get("cart", {})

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
