from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from db.base import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String, unique=True, nullable=False)
    description = Column(String)
    price =Column(Integer)
    available_quantity =Column(Integer)
    product_url=Column(String)
    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=False,
        index=True
    )

    category = relationship(
        "Category",
        back_populates="products"
    )

    cart_items = relationship(
        "Cart",
        back_populates="product"
    )

    order_details = relationship(
        "OrderDetail",
        back_populates="product"
    )
