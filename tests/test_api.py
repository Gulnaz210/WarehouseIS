
import pytest

from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine
from sqlalchemy.pool import StaticPool

from main import app
from app.database.db import get_session
from app.database.models import Category, Supplier


# Отдельная временная база данных для тестов
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)


@pytest.fixture
def client():
    SQLModel.metadata.create_all(test_engine)

    with Session(test_engine) as session:
        category = Category(
            name="Тестовая категория",
            description="Категория для тестов"
        )

        supplier = Supplier(
            name="Тестовый поставщик",
            phone="87001234567",
            email="test@example.com"
        )

        session.add(category)
        session.add(supplier)
        session.commit()
        session.refresh(category)
        session.refresh(supplier)

        category_id = category.id
        supplier_id = supplier.id

    def override_get_session():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    with TestClient(app) as test_client:
        yield test_client, category_id, supplier_id

    app.dependency_overrides.clear()
    SQLModel.metadata.drop_all(test_engine)


def test_home(client):
    test_client, _, _ = client

    response = test_client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "Warehouse Information System"


def test_get_products(client):
    test_client, _, _ = client

    response = test_client.get("/products")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_product(client):
    test_client, category_id, supplier_id = client

    product_data = {
        "name": "Тестовый ноутбук",
        "description": "Ноутбук для тестирования",
        "price": 250000,
        "quantity": 10,
        "category_id": category_id,
        "supplier_id": supplier_id
    }

    response = test_client.post("/products", json=product_data)

    assert response.status_code == 200
    assert response.json()["name"] == "Тестовый ноутбук"
    assert response.json()["price"] == 250000


def test_get_product_by_id(client):
    test_client, category_id, supplier_id = client

    product_data = {
        "name": "Монитор",
        "description": "Тестовый монитор",
        "price": 80000,
        "quantity": 5,
        "category_id": category_id,
        "supplier_id": supplier_id
    }

    created = test_client.post("/products", json=product_data)
    product_id = created.json()["id"]

    response = test_client.get(f"/products/{product_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Монитор"


def test_update_product(client):
    test_client, category_id, supplier_id = client

    product_data = {
        "name": "Старое название",
        "description": "Описание",
        "price": 10000,
        "quantity": 5,
        "category_id": category_id,
        "supplier_id": supplier_id
    }

    created = test_client.post("/products", json=product_data)
    product_id = created.json()["id"]

    response = test_client.put(
        f"/products/{product_id}",
        json={"name": "Новое название", "price": 15000}
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Новое название"
    assert response.json()["price"] == 15000


def test_delete_product(client):
    test_client, category_id, supplier_id = client

    product_data = {
        "name": "Товар для удаления",
        "description": "Тест",
        "price": 5000,
        "quantity": 2,
        "category_id": category_id,
        "supplier_id": supplier_id
    }

    created = test_client.post("/products", json=product_data)
    product_id = created.json()["id"]

    response = test_client.delete(f"/products/{product_id}")

    assert response.status_code == 200

    check = test_client.get(f"/products/{product_id}")

    assert check.status_code == 404


def test_product_not_found(client):
    test_client, _, _ = client

    response = test_client.get("/products/99999")

    assert response.status_code == 404


def test_invalid_product_data(client):
    test_client, category_id, supplier_id = client

    product_data = {
        "name": "A",
        "description": "Неверное название",
        "price": -100,
        "quantity": -5,
        "category_id": category_id,
        "supplier_id": supplier_id
    }

    response = test_client.post("/products", json=product_data)

    assert response.status_code == 422
