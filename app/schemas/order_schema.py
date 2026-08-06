from pydantic import BaseModel
from datetime import datetime


class OrderCreate(BaseModel):        
    user_id: int
    payment_method: str


class OrderDetailRead(BaseModel):   
    order_detail_id: int
    product_id: int
    quantity: int
    price: int

    model_config = {"from_attributes": True}


class OrderRead(BaseModel):         
    order_id: int
    user_id: int
    order_date: datetime
    payment_method: str
    Total_amount: int
    details: list[OrderDetailRead]

    model_config = {"from_attributes": True}


class CheckoutResponse(BaseModel):    
    message: str
    order: OrderRead
