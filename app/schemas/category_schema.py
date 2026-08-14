from pydantic import BaseModel, ConfigDict, Field


class CategoryRegister(BaseModel):
    category_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
    )


class CategoryRead(BaseModel):
    id: int
    category_name: str

    model_config = ConfigDict(from_attributes=True)
