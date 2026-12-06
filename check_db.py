
from sqlmodel import Session, select

from app.database.db import engine
from app.database.models import (
    Category,
    Supplier,
    Product,
    StockMovement
)

with Session(engine) as session:
    categories = session.exec(select(Category)).all()
    suppliers = session.exec(select(Supplier)).all()
    products = session.exec(select(Product)).all()
    movements = session.exec(select(StockMovement)).all()

    print("\n===== РЕЗУЛЬТАТ ПРОВЕРКИ БАЗЫ =====")
    print("Категории:", len(categories))
    print("Поставщики:", len(suppliers))
    print("Товары:", len(products))
    print("Движение товаров:", len(movements))

    print("\n===== СПИСОК ТОВАРОВ =====")
    for product in products:
        print(product.name, "-", product.price, "тг")
