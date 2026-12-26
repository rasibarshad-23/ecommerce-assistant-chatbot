import json
import pytest

from app import create_app


@pytest.fixture
def tracking_client(tmp_path):
    products_file = tmp_path / "products.json"
    orders_file = tmp_path / "orders.json"

    products = [{
        "id": "P001",
        "name": "Samsung Galaxy A15",
        "category": "Mobile",
        "brand": "Samsung",
        "price": 45000,
        "stock": 5,
        "description": "Samsung smartphone"
    }]

    products_file.write_text(json.dumps(products), encoding="utf-8")

    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "tracking-test-secret",
        "PRODUCTS_FILE": products_file,
        "ORDERS_FILE": orders_file
    })

    return app.test_client()


def place_test_order(client):
    client.post("/api/cart/items", json={
        "product_id": "P001",
        "quantity": 1
    })

    response = client.post("/api/orders/checkout", json={
        "name": "Test User",
        "phone": "03001234567",
        "address": "House 12, Model Town, Lahore"
    })

    return response.json["order"]["order_id"]


def test_track_existing_order(tracking_client):
    order_id = place_test_order(tracking_client)
    response = tracking_client.get(f"/api/orders/tracking/{order_id}")
    assert response.status_code == 200
    assert response.json["tracking"]["status"] == "Placed"


def test_track_unknown_order(tracking_client):
    response = tracking_client.get("/api/orders/tracking/ORD-UNKNOWN")
    assert response.status_code == 404


def test_cancel_order_successfully(tracking_client):
    order_id = place_test_order(tracking_client)
    response = tracking_client.post(
        f"/api/orders/{order_id}/cancel",
        json={"phone_last4": "4567"}
    )
    assert response.status_code == 200
    assert response.json["order"]["status"] == "Cancelled"


def test_cancel_order_wrong_phone(tracking_client):
    order_id = place_test_order(tracking_client)
    response = tracking_client.post(
        f"/api/orders/{order_id}/cancel",
        json={"phone_last4": "9999"}
    )
    assert response.status_code == 403


def test_cancel_order_invalid_digits(tracking_client):
    order_id = place_test_order(tracking_client)
    response = tracking_client.post(
        f"/api/orders/{order_id}/cancel",
        json={"phone_last4": "123"}
    )
    assert response.status_code == 400


def test_cancel_order_twice(tracking_client):
    order_id = place_test_order(tracking_client)
    tracking_client.post(
        f"/api/orders/{order_id}/cancel",
        json={"phone_last4": "4567"}
    )
    response = tracking_client.post(
        f"/api/orders/{order_id}/cancel",
        json={"phone_last4": "4567"}
    )
    assert response.status_code == 400

