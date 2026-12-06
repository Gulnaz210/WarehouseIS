from sqlmodel import Session, select

from app.database.models import (
    Category,
    Supplier,
    Product,
    StockMovement
)
from app.database.db import engine, init_db


def seed_database():
    init_db()

    with Session(engine) as session:
        if session.exec(select(Category)).first():
            print("База уже содержит данные. Повторное заполнение не требуется.")
            return

        categories = [
            Category(name="Электроника", description="Электронные устройства"),
            Category(name="Мебель", description="Мебель для дома и офиса"),
            Category(name="Канцелярия", description="Канцелярские товары")
        ]

        suppliers = [
            Supplier(name="TechMarket", phone="+77011234567",
                     email="tech@example.com"),
            Supplier(name="MebelPro", phone="+77017654321",
                     email="mebel@example.com"),
            Supplier(name="OfficePlus", phone="+77015556677",
                     email="office@example.com")
        ]

        session.add_all(categories + suppliers)
        session.commit()

        products = [
            Product(name="Ноутбук Lenovo", price=350000,
                    quantity=10, category_id=1, supplier_id=1),
            Product(name="Офисный стол", price=75000,
                    quantity=15, category_id=2, supplier_id=2),
            Product(name="Бумага A4", price=2500,
                    quantity=100, category_id=3, supplier_id=3)
        ]

        session.add_all(products)
        session.commit()

        movements = [
            StockMovement(product_id=1, movement_type="Приход", quantity=10),
            StockMovement(product_id=2, movement_type="Приход", quantity=15),
            StockMovement(product_id=3, movement_type="Расход", quantity=5)
        ]

        session.add_all(movements)
        session.commit()

    print("Тестовые данные успешно добавлены!")


if __name__ == "__main__":
    seed_database()
