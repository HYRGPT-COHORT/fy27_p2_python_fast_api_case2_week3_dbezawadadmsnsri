from pydantic import BaseModel, Field
from typing import Optional                    


class CartItemUpdate(BaseModel):
    quantity: int = Field(..., gt=0)


class CartItemCreate(BaseModel):
    user_id: int
    product_id: int
    quantity: int = Field(default=1, gt=0)


class CartItemDeleteResponse(BaseModel):
    message: str


class ProductSummary(BaseModel):
    id: int
    product_name: str
    price: float
    product_url: Optional[str] = None          
    model_config = {"from_attributes": True}


class CartItemRead(BaseModel):
    id: int
    user_id: int
    product_id: int
    quantity: int
    product: ProductSummary

    model_config = {"from_attributes": True}
