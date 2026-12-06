from app.schemas import ProductCreate, ProductUpdate
from fastapi import FastAPI, HTTPException, Depends
from sqlmodel import Session, select

from app.database.db import engine, get_session, init_db
from app.database.models import Product, Category, Supplier

app = FastAPI(
    title="Warehouse Information System API",
    description="REST API для складской информационной системы",
    version="1.0.0"
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def home():
    return {
        "message": "Warehouse API работает!",
        "project": "Warehouse Information System"
    }


# Получить все товары
@app.get("/products")
def get_products(session: Session = Depends(get_session)):
    products = session.exec(select(Product)).all()
    return products


# Получить товар по ID
@app.get("/products/{product_id}")
def get_product(
    product_id: int,
    session: Session = Depends(get_session)
):
    product = session.get(Product, product_id)

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Товар не найден"
        )

    return product


# Добавить новый товар
@app.post("/products")
def create_product(
    product_data: ProductCreate,
    session: Session = Depends(get_session)
):
    product = Product(**product_data.model_dump())

    session.add(product)
    session.commit()
    session.refresh(product)

    return product


# Изменить товар
@app.put("/products/{product_id}")
def update_product(
    product_id: int,
    updated_data: ProductUpdate,
    session: Session = Depends(get_session)
):
    product = session.get(Product, product_id)

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Товар не найден"
        )

    product_data = updated_data.model_dump(exclude_unset=True)

    for key, value in product_data.items():
        setattr(product, key, value)

    session.add(product)
    session.commit()
    session.refresh(product)

    return product


# Удалить товар
@app.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    session: Session = Depends(get_session)
):
    product = session.get(Product, product_id)

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Товар не найден"
        )

    session.delete(product)
    session.commit()

    return {"message": "Товар успешно удалён"}
