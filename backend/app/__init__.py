from flask import Flask, jsonify
from app.config import Config
from app.routes.product_routes import product_bp
from app.routes.cart_routes import cart_bp
from app.services.product_service import ProductService


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    app.config["PRODUCT_SERVICE"] = ProductService(app.config["PRODUCTS_FILE"])

    app.register_blueprint(product_bp)
    app.register_blueprint(cart_bp)

    @app.get("/")
    def home():
        return jsonify({
            "success": True,
            "message": "E-commerce Assistant API is running."
        })

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"success": False, "error": "Resource not found."}), 404

    return app
