from typing import Optional, List
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Relationship


# 1. Категории товаров
class Category(SQLModel, table=True):
    __tablename__ = "Категории"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)

    products: List["Product"] = Relationship(back_populates="category")


# 2. Поставщики
class Supplier(SQLModel, table=True):
    __tablename__ = "Поставщики"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=150)
    phone: Optional[str] = Field(default=None, max_length=20)
    email: Optional[str] = Field(default=None, max_length=100)

    products: List["Product"] = Relationship(back_populates="supplier")


# 3. Товары
class Product(SQLModel, table=True):
    __tablename__ = "Товары"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=150)
    description: Optional[str] = Field(default=None, max_length=255)
    price: float
    quantity: int = Field(default=0)

    category_id: int = Field(foreign_key="Категории.id")
    supplier_id: int = Field(foreign_key="Поставщики.id")

    category: Optional[Category] = Relationship(back_populates="products")
    supplier: Optional[Supplier] = Relationship(back_populates="products")

    movements: List["StockMovement"] = Relationship(
        back_populates="product"
    )


# 4. Движение товаров
class StockMovement(SQLModel, table=True):
    __tablename__ = "ДвижениеТоваров"

    id: Optional[int] = Field(default=None, primary_key=True)
    movement_type: str = Field(max_length=20)
    quantity: int
    movement_date: datetime = Field(
    default_factory=lambda: datetime.now(timezone.utc)
)

    product_id: int = Field(foreign_key="Товары.id")

    product: Optional[Product] = Relationship(back_populates="movements")
