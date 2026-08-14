from pydantic import BaseModel
from typing import Optional


class CartRegister(BaseModel):
    product_id: int
    quantity: int

    class Config:
        from_attributes = True


class CartUpdate(BaseModel):
    quantity: int

    class Config:
        from_attributes = True



class CartRead(BaseModel):
    id: int
    user_id: int
    product_id: int
    quantity: int

    class Config:
        from_attributes = True
