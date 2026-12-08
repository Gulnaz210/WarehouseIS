from sqlmodel import Session, select
from app.database.db import engine, init_db
from app.database.models import Category, Supplier, Product, StockMovement


def seed_database():
    init_db()
    with Session(engine) as session:
        if session.exec(select(Category)).first():
            print("Деректер базасы бұрын толтырылған.")
            return

        categories = [
            Category(name="Электроника", description="Электрондық құрылғылар"),
            Category(name="Жиһаз", description="Кеңсе және үй жиһазы"),
            Category(name="Кеңсе тауарлары", description="Қағаз және кеңсе керек-жарақтары"),
        ]
        suppliers = [
            Supplier(name="TechMarket", phone="+77011234567", email="tech@example.com"),
            Supplier(name="MebelPro", phone="+77017654321", email="mebel@example.com"),
            Supplier(name="OfficePlus", phone="+77015556677", email="office@example.com"),
        ]
        session.add_all(categories + suppliers)
        session.commit()
        for obj in categories + suppliers:
            session.refresh(obj)

        products = [
            Product(name="Ноутбук Lenovo", description="Ноутбук для офиса", price=350000,
                    quantity=10, category_id=categories[0].id, supplier_id=suppliers[0].id),
            Product(name="Офисный стол", description="Стол рабочий", price=75000,
                    quantity=15, category_id=categories[1].id, supplier_id=suppliers[1].id),
            Product(name="Бумага A4", description="Бумага 500 листов", price=2500,
                    quantity=100, category_id=categories[2].id, supplier_id=suppliers[2].id),
        ]
        session.add_all(products)
        session.commit()
        for product in products:
            session.refresh(product)
            session.add(StockMovement(product_id=product.id, movement_type="Приход",
                                      quantity=product.quantity))
        session.commit()
    print("Тестовые данные добавылды!")


if __name__ == "__main__":
    seed_database()
