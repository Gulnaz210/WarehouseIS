import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database.db import get_session
from app.database.models import Category, Supplier

test_engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                            poolclass=StaticPool)


@pytest.fixture
def client():
    SQLModel.metadata.create_all(test_engine)
    with Session(test_engine) as session:
        category = Category(name="Тест санаты")
        supplier = Supplier(name="Тест жеткізуші")
        session.add_all([category, supplier])
        session.commit()
        session.refresh(category)
        session.refresh(supplier)
        ids = (category.id, supplier.id)

    def override_session():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    with TestClient(app) as test_client:
        yield test_client, ids[0], ids[1]
    app.dependency_overrides.clear()
    SQLModel.metadata.drop_all(test_engine)


def payload(category_id, supplier_id, **overrides):
    data = {"name":"Тест ноутбук", "description":"Тест", "price":250000,
            "quantity":5, "category_id":category_id, "supplier_id":supplier_id}
    data.update(overrides)
    return data


def test_home(client):
    c, _, _ = client
    r = c.get("/")
    assert r.status_code == 200
    assert r.json()["project"] == "Warehouse Information System"


def test_get_products(client):
    c, _, _ = client
    r = c.get("/products")
    assert r.status_code == 200 and isinstance(r.json(), list)


def test_create_product(client):
    c, cat, sup = client
    r = c.post("/products", json=payload(cat, sup))
    assert r.status_code == 201
    assert r.json()["name"] == "Тест ноутбук"


def test_get_product_by_id(client):
    c, cat, sup = client
    created = c.post("/products", json=payload(cat, sup)).json()
    r = c.get(f'/products/{created["id"]}')
    assert r.status_code == 200 and r.json()["id"] == created["id"]


def test_update_product(client):
    c, cat, sup = client
    created = c.post("/products", json=payload(cat, sup)).json()
    r = c.put(f'/products/{created["id"]}', json={"name":"Жаңа атау", "price":300000})
    assert r.status_code == 200
    assert r.json()["name"] == "Жаңа атау"


def test_delete_product(client):
    c, cat, sup = client
    created = c.post("/products", json=payload(cat, sup)).json()
    r = c.delete(f'/products/{created["id"]}')
    assert r.status_code == 200
    assert c.get(f'/products/{created["id"]}').status_code == 404


def test_product_not_found(client):
    c, _, _ = client
    assert c.get("/products/99999").status_code == 404


def test_invalid_product_data(client):
    c, cat, sup = client
    assert c.post("/products", json=payload(cat, sup, name="A", price=-1, quantity=-1)).status_code == 422


def test_invalid_foreign_key(client):
    c, _, sup = client
    r = c.post("/products", json=payload(9999, sup))
    assert r.status_code == 400


def test_stock_movement(client):
    c, cat, sup = client
    product = c.post("/products", json=payload(cat, sup, quantity=5)).json()
    r = c.post(f'/products/{product["id"]}/movements',
               params={"movement_type":"Расход", "quantity":2})
    assert r.status_code == 200
    assert c.get(f'/products/{product["id"]}').json()["quantity"] == 3


def test_prevent_negative_stock(client):
    c, cat, sup = client
    product = c.post("/products", json=payload(cat, sup, quantity=1)).json()
    r = c.post(f'/products/{product["id"]}/movements',
               params={"movement_type":"Расход", "quantity":2})
    assert r.status_code == 400
