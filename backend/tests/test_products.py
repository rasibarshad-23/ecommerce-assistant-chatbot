import json
import pytest
from app import create_app
from app.services.product_service import ProductService


@pytest.fixture
def client(tmp_path):
    products_file = tmp_path / "products.json"

    products_file.write_text(json.dumps([
        {
            "id": "P001",
            "name": "Samsung Galaxy A15",
            "category": "Mobile",
            "brand": "Samsung",
            "price": 45000,
            "stock": 5,
            "description": "128GB smartphone"
        },
        {
            "id": "P002",
            "name": "HP Pavilion 15",
            "category": "Laptop",
            "brand": "HP",
            "price": 165000,
            "stock": 0,
            "description": "Core i5 laptop"
        }
    ]), encoding="utf-8")

    app = create_app({
        "TESTING": True,
        "PRODUCTS_FILE": products_file
    })

    return app.test_client()


def test_home_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json["success"] is True


def test_get_all_products(client):
    response = client.get("/api/products/")
    assert response.status_code == 200
    assert response.json["count"] == 2


def test_search_product(client):
    response = client.get("/api/products/?q=Samsung")
    assert response.status_code == 200
    assert response.json["count"] == 1
    assert response.json["products"][0]["id"] == "P001"


def test_category_filter(client):
    response = client.get("/api/products/?category=Laptop")
    assert response.status_code == 200
    assert response.json["count"] == 1


def test_budget_filter(client):
    response = client.get("/api/products/?max_price=50000")
    assert response.status_code == 200
    assert response.json["count"] == 1


def test_invalid_budget(client):
    response = client.get("/api/products/?max_price=-100")
    assert response.status_code == 400


def test_get_product_details(client):
    response = client.get("/api/products/P001")
    assert response.status_code == 200
    assert response.json["product"]["name"] == "Samsung Galaxy A15"


def test_product_not_found(client):
    response = client.get("/api/products/P999")
    assert response.status_code == 404


def test_available_stock():
    service = ProductService("app/data/products.json")
    assert service.can_purchase("P001", 1) is True


def test_out_of_stock():
    service = ProductService("app/data/products.json")
    assert service.can_purchase("P003", 1) is False


def test_invalid_quantity():
    service = ProductService("app/data/products.json")

    with pytest.raises(ValueError):
        service.can_purchase("P001", 0)
