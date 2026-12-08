from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.database.db import get_session
from app.database.models import Product, Category, Supplier, StockMovement
from app.schemas import ProductCreate, ProductUpdate

router = APIRouter(tags=["Товары"])


@router.get("/products")
def list_products(session: Session = Depends(get_session)):
    return session.exec(select(Product).order_by(Product.id)).all()


@router.get("/products/{product_id}")
def get_product(product_id: int, session: Session = Depends(get_session)):
    product = session.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Товар не найден")
    return product


@router.post("/products", status_code=status.HTTP_201_CREATED)
def create_product(data: ProductCreate, session: Session = Depends(get_session)):
    if session.get(Category, data.category_id) is None:
        raise HTTPException(status_code=400, detail="Указанная категория не существует")
    if session.get(Supplier, data.supplier_id) is None:
        raise HTTPException(status_code=400, detail="Указанный поставщик не существует")
    product = Product(**data.model_dump())
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


@router.put("/products/{product_id}")
def update_product(product_id: int, data: ProductUpdate, session: Session = Depends(get_session)):
    product = session.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Товар не найден")
    values = data.model_dump(exclude_unset=True)
    if "category_id" in values and session.get(Category, values["category_id"]) is None:
        raise HTTPException(status_code=400, detail="Указанная категория не существует")
    if "supplier_id" in values and session.get(Supplier, values["supplier_id"]) is None:
        raise HTTPException(status_code=400, detail="Указанный поставщик не существует")
    for key, value in values.items():
        setattr(product, key, value)
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


@router.delete("/products/{product_id}")
def delete_product(product_id: int, session: Session = Depends(get_session)):
    product = session.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Товар не найден")
    movements = session.exec(select(StockMovement).where(StockMovement.product_id == product_id)).all()
    for movement in movements:
        session.delete(movement)
    session.delete(product)
    session.commit()
    return {"message": "Товар успешно удалён"}


@router.get("/categories")
def list_categories(session: Session = Depends(get_session)):
    return session.exec(select(Category).order_by(Category.name)).all()


@router.get("/suppliers")
def list_suppliers(session: Session = Depends(get_session)):
    return session.exec(select(Supplier).order_by(Supplier.name)).all()


@router.get("/movements")
def list_movements(session: Session = Depends(get_session)):
    return session.exec(select(StockMovement).order_by(StockMovement.movement_date.desc())).all()


@router.post("/products/{product_id}/movements")
def create_movement(product_id: int, movement_type: str, quantity: int,
                    session: Session = Depends(get_session)):
    product = session.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Товар не найден")
    if movement_type not in {"Приход", "Расход"} or quantity <= 0:
        raise HTTPException(status_code=400, detail="Тип операции или количество указаны неверно")
    if movement_type == "Расход" and product.quantity < quantity:
        raise HTTPException(status_code=400, detail="Недостаточно товара на складе")
    product.quantity += quantity if movement_type == "Приход" else -quantity
    movement = StockMovement(product_id=product_id, movement_type=movement_type, quantity=quantity)
    session.add(product)
    session.add(movement)
    session.commit()
    session.refresh(movement)
    return movement
