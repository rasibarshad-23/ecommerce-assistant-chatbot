import json
import pytest

from app import create_app


@pytest.fixture
def order_client(tmp_path):
    products_file = tmp_path / "products.json"
    orders_file = tmp_path / "orders.json"

    products = [
        {
            "id": "P001",
            "name": "Samsung Galaxy A15",
            "category": "Mobile",
            "brand": "Samsung",
            "price": 45000,
            "stock": 5,
            "description": "Samsung smartphone"
        }
    ]

    products_file.write_text(json.dumps(products), encoding="utf-8")

    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "PRODUCTS_FILE": products_file,
        "ORDERS_FILE": orders_file
    })

    return app.test_client()


def test_checkout_empty_cart(order_client):
    response = order_client.post("/api/orders/checkout", json={
        "name": "Test User",
        "phone": "03001234567",
        "address": "House 12, Model Town, Lahore"
    })
    assert response.status_code == 400


def test_checkout_missing_details(order_client):
    order_client.post("/api/cart/items", json={
        "product_id": "P001", "quantity": 1
    })
    response = order_client.post("/api/orders/checkout", json={
        "name": "Test User"
    })
    assert response.status_code == 400


def test_checkout_invalid_phone(order_client):
    order_client.post("/api/cart/items", json={
        "product_id": "P001", "quantity": 1
    })
    response = order_client.post("/api/orders/checkout", json={
        "name": "Test User",
        "phone": "123",
        "address": "House 12, Model Town, Lahore"
    })
    assert response.status_code == 400


def test_successful_checkout(order_client):
    order_client.post("/api/cart/items", json={
        "product_id": "P001", "quantity": 2
    })
    response = order_client.post("/api/orders/checkout", json={
        "name": "Test User",
        "phone": "03001234567",
        "address": "House 12, Model Town, Lahore"
    })

    assert response.status_code == 201
    assert response.json["order"]["total_price"] == 90000
    assert response.json["order"]["status"] == "Placed"
    assert response.json["order"]["order_id"].startswith("ORD-")


def test_checkout_with_coupon(order_client):
    order_client.post("/api/cart/items", json={
        "product_id": "P001", "quantity": 2
    })
    order_client.post("/api/cart/coupon", json={"code": "SAVE10"})

    response = order_client.post("/api/orders/checkout", json={
        "name": "Test User",
        "phone": "03001234567",
        "address": "House 12, Model Town, Lahore"
    })

    assert response.status_code == 201
    assert response.json["order"]["discount"] == 9000
    assert response.json["order"]["total_price"] == 81000


def test_cart_cleared_after_checkout(order_client):
    order_client.post("/api/cart/items", json={
        "product_id": "P001", "quantity": 1
    })
    order_client.post("/api/orders/checkout", json={
        "name": "Test User",
        "phone": "03001234567",
        "address": "House 12, Model Town, Lahore"
    })

    response = order_client.get("/api/cart/")
    assert response.json["cart"]["total_items"] == 0


def test_order_history(order_client):
    order_client.post("/api/cart/items", json={
        "product_id": "P001", "quantity": 1
    })
    order_client.post("/api/orders/checkout", json={
        "name": "Test User",
        "phone": "03001234567",
        "address": "House 12, Model Town, Lahore"
    })

    response = order_client.get("/api/orders/")
    assert response.status_code == 200
    assert len(response.json["orders"]) == 1


def test_order_details(order_client):
    order_client.post("/api/cart/items", json={
        "product_id": "P001", "quantity": 1
    })
    checkout = order_client.post("/api/orders/checkout", json={
        "name": "Test User",
        "phone": "03001234567",
        "address": "House 12, Model Town, Lahore"
    })

    order_id = checkout.json["order"]["order_id"]
    response = order_client.get(f"/api/orders/{order_id}")

    assert response.status_code == 200
    assert response.json["order"]["order_id"] == order_id


def test_order_not_found(order_client):
    response = order_client.get("/api/orders/ORD-UNKNOWN")
    assert response.status_code == 404

