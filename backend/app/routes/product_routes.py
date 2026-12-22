from flask import Blueprint, current_app, jsonify, request


product_bp = Blueprint("products", __name__, url_prefix="/api/products")


@product_bp.get("/")
def get_products():
    service = current_app.config["PRODUCT_SERVICE"]

    query = request.args.get("q", "")
    category = request.args.get("category")
    price = request.args.get("max_price")

    try:
        max_price = float(price) if price is not None else None

        if max_price is not None and max_price < 0:
            raise ValueError

        products = service.search_products(query, category, max_price)
        return jsonify({"success": True, "count": len(products), "products": products})

    except ValueError:
        return jsonify({"success": False, "error": "Invalid maximum price."}), 400


@product_bp.get("/<product_id>")
def get_product(product_id):
    service = current_app.config["PRODUCT_SERVICE"]
    product = service.get_product(product_id)

    if product is None:
        return jsonify({"success": False, "error": "Product not found."}), 404

    return jsonify({"success": True, "product": product})
