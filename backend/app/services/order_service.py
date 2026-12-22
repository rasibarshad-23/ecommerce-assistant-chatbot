import json
from pathlib import Path


class OrderService:
    def __init__(self, orders_file):
        self.orders_file = Path(orders_file)
        self.orders_file.parent.mkdir(parents=True, exist_ok=True)

        if not self.orders_file.exists():
            self._save([])

    def _load(self):
        try:
            with self.orders_file.open("r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError) as error:
            raise RuntimeError("Unable to load orders.") from error

    def _save(self, orders):
        try:
            with self.orders_file.open("w", encoding="utf-8") as file:
                json.dump(orders, file, indent=4)
        except OSError as error:
            raise RuntimeError("Unable to save orders.") from error

    def create_order(self, order):
        orders = self._load()
        orders.append(order)
        self._save(orders)
        return order

    def get_orders(self):
        return self._load()

    def get_order(self, order_id):
        return next(
            (order for order in self._load()
             if order["order_id"] == order_id),
            None
        )

    def update_order_status(self, order_id, status):
        orders = self._load()

        for order in orders:
            if order["order_id"] == order_id:
                order["status"] = status
                self._save(orders)
                return order

        return None
