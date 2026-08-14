from pydantic import BaseModel, ConfigDict, Field
from schemas.category_schema import CategoryRead


class ProductRead(BaseModel):
    id: int
    product_name: str
    description: str | None = None
    price: int
    available_quantity: int         
    product_url: str | None = None   
    category_id: int
    category: CategoryRead | None = None

    model_config = ConfigDict(from_attributes=True)


class ProductRegister(BaseModel):
    product_name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(..., min_length=1, max_length=1000)
    price: int = Field(..., gt=0)
    available_quantity: int = Field(..., ge=0)
    product_url: str | None = Field(default=None, max_length=200)
    category_id: int


class ProductUpdate(BaseModel):
    product_name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, min_length=1, max_length=1000)
    price: int | None = Field(default=None, gt=0)
    available_quantity: int | None = Field(default=None, ge=0)
    product_url: str | None = Field(default=None, max_length=200)
    category_id: int | None = None