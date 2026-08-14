from sqlalchemy import Column,Integer,String,ForeignKey,DateTime
from db.base import Base
from sqlalchemy.orm import relationship

class Order(Base):
    __tablename__="orders"

    order_id=Column(Integer,primary_key=True,index=True)
    user_id=Column(ForeignKey("users.id"),nullable=False,index=True)
    order_date=Column(DateTime,nullable=False)
    payment_method=Column(String)
    Total_amount=Column(Integer,nullable=False)

    
    user= relationship("User",back_populates="orders")
    details=relationship("OrderDetail",back_populates="order")



class OrderDetail(Base):
    __tablename__="order_details"
    order_detail_id=Column(Integer,primary_key=True,index=True)
    order_id=Column(Integer,ForeignKey("orders.order_id"),nullable=False,index=True)
    product_id=Column(ForeignKey("products.id"),nullable=False)
    quantity=Column(Integer,nullable=False)
    price=Column(Integer,nullable=False)


    order=relationship("Order",back_populates="details")
    product=relationship("Product",back_populates="order_details")
