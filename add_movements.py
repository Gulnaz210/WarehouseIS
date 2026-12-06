
from sqlmodel import Session, select

from app.database.db import engine
from app.database.models import Product, StockMovement

with Session(engine) as session:
    existing = session.exec(select(StockMovement)).first()

    if existing:
        print("Операции уже существуют. Добавление пропущено.")
    else:
        products = session.exec(select(Product).order_by(Product.id)).all()

        if len(products) < 3:
            print("Недостаточно товаров для создания операций.")
        else:
            movements = [
                StockMovement(
                    product_id=products[0].id,
                    movement_type="Приход",
                    quantity=10
                ),
                StockMovement(
                    product_id=products[1].id,
                    movement_type="Приход",
                    quantity=15
                ),
                StockMovement(
                    product_id=products[2].id,
                    movement_type="Расход",
                    quantity=5
                )
            ]

            session.add_all(movements)
            session.commit()

            print("Три операции успешно добавлены!")
