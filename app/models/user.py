from sqlalchemy import Boolean, Column, Integer, String
from sqlalchemy.orm import relationship
from db.base import Base


class User(Base):
    __tablename__ = "users"

    id        = Column(Integer, primary_key=True, index=True)
    name      = Column(String, nullable=False)
    email     = Column(String, unique=True, nullable=False)
    password  = Column(String, nullable=False)
    mobile    = Column(String)
    role      = Column(String, nullable=False, default="customer") 
    is_active = Column(Boolean, default=True)

    cart_items = relationship("Cart", back_populates="user")
    orders     = relationship("Order", back_populates="user")
