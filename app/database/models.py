from datetime import datetime, timezone
from typing import Optional, List

from sqlmodel import SQLModel, Field, Relationship


class Category(SQLModel, table=True):
    __tablename__ = "categories"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)

    products: List["Product"] = Relationship(back_populates="category")


class Supplier(SQLModel, table=True):
    __tablename__ = "suppliers"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, max_length=150)
    phone: Optional[str] = Field(default=None, max_length=30)
    email: Optional[str] = Field(default=None, max_length=120)

    products: List["Product"] = Relationship(back_populates="supplier")


class Product(SQLModel, table=True):
    __tablename__ = "products"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, max_length=150)
    description: Optional[str] = Field(default=None, max_length=500)
    price: float = Field(gt=0)
    quantity: int = Field(default=0, ge=0)
    category_id: int = Field(foreign_key="categories.id", index=True)
    supplier_id: int = Field(foreign_key="suppliers.id", index=True)

    category: Optional[Category] = Relationship(back_populates="products")
    supplier: Optional[Supplier] = Relationship(back_populates="products")
    movements: List["StockMovement"] = Relationship(back_populates="product")


class StockMovement(SQLModel, table=True):
    __tablename__ = "stock_movements"

    id: Optional[int] = Field(default=None, primary_key=True)
    movement_type: str = Field(max_length=20)
    quantity: int = Field(gt=0)
    movement_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    product_id: int = Field(foreign_key="products.id", index=True)

    product: Optional[Product] = Relationship(back_populates="movements")
