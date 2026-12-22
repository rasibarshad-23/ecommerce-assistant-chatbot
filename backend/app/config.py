import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-secret-key")
    PRODUCTS_FILE = BASE_DIR / "data" / "products.json"
    ORDERS_FILE = BASE_DIR / "data" / "orders.json"
    TESTING = False
