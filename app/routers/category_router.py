from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.base import get_db
from models.category import Category
from schemas.category_schema import CategoryRead, CategoryRegister


category_router = APIRouter(
    prefix="/api/categories",
    tags=["Categories"],
)


@category_router.post(
    "/create/",
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
)
def add_category(
    request: CategoryRegister,
    db: Session = Depends(get_db),
):
    existing_category = (
        db.query(Category)
        .filter(Category.category_name == request.category_name)
        .first()
    )

    if existing_category is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category is already registered",
        )

    new_category = Category(
        category_name=request.category_name,
    )

    db.add(new_category)
    db.commit()
    db.refresh(new_category)

    return new_category


@category_router.get(
    "/list/",
    response_model=list[CategoryRead],
)
def category_list(
    db: Session = Depends(get_db),
):
    categories = db.query(Category).all()
    return categories
