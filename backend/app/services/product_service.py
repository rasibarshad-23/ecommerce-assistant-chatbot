import json
from pathlib import Path


class ProductService:
    def __init__(self, products_file):
        self.products_file = Path(products_file)

    def get_all_products(self):
        try:
            with open(self.products_file, "r", encoding="utf-8") as file:
                return json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            raise RuntimeError("Unable to load product catalog.") from error

    def search_products(self, query="", category=None, max_price=None):
        if not isinstance(query, str):
            raise ValueError("Search query must be text.")

        if max_price is not None and max_price < 0:
            raise ValueError("Maximum price cannot be negative.")

        products = self.get_all_products()
        results = []

        for product in products:
            matches_query = query.lower() in (
                product["name"] + " " + product["brand"] + " " +
                product["description"]
            ).lower()

            matches_category = (
                category is None or
                product["category"].lower() == category.lower()
            )

            matches_price = (
                max_price is None or product["price"] <= max_price
            )

            if matches_query and matches_category and matches_price:
                results.append(product)

        return results

    def get_product(self, product_id):
        for product in self.get_all_products():
            if product["id"].lower() == product_id.lower():
                return product
        return None

    def update_stock_for_order(self, items, restore=False):
        products = self.get_all_products()

        for item in items:
            product = next(
                (p for p in products if p["id"].lower() == item["product_id"].lower()),
                None
            )

            if product is None:
                raise RuntimeError("Product not found while updating stock.")

            quantity = item["quantity"]

            if not restore and product["stock"] < quantity:
                raise RuntimeError("Insufficient stock for " + product["name"])

        for item in items:
            product = next(
                p for p in products if p["id"].lower() == item["product_id"].lower()
            )

            if restore:
                product["stock"] += item["quantity"]
            else:
                product["stock"] -= item["quantity"]

        try:
            with self.products_file.open("w", encoding="utf-8") as file:
                json.dump(products, file, indent=4)
        except OSError as error:
            raise RuntimeError("Unable to update product stock.") from error
    def can_purchase(self, product_id, quantity=1):
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            raise ValueError("Quantity must be a positive integer.")

        product = self.get_product(product_id)

        if product is None:
            return False

        return product["stock"] >= quantity
