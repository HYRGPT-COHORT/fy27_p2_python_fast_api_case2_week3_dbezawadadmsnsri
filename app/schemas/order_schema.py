from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class OrderDetailRead(BaseModel):
    id: int
    order_id: int
    product_id: int
    quantity: int
    price: float

    class Config:
        from_attributes = True


class OrderRead(BaseModel):
    order_id: int
    user_id: int
    order_date: datetime
    payment_method: str
    Total_amount: float
    order_details: Optional[List[OrderDetailRead]] = []

    class Config:
        from_attributes = True
