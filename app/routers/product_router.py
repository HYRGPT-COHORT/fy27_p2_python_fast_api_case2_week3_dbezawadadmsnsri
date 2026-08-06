from typing import Optional
from fastapi import Query
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.base import get_db
from models.category import Category
from models.product import Product
from schemas.product_schema import ProductRead, ProductRegister


product_router = APIRouter(
    prefix="/api/products",
    tags=["Products"],
)


@product_router.get(
    "/list/",
    response_model=list[ProductRead],
)
def list_products(
    db: Session = Depends(get_db),
):
    return db.query(Product).all()



@product_router.post( "/create/",
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
)
def add_product(
    request: ProductRegister,
    db: Session = Depends(get_db),
):
    db_category = (
        db.query(Category)
        .filter(Category.id == request.category_id)
        .first()
    )

    if db_category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    new_product = Product(
        product_name=request.product_name,
        description=request.description,
        price=request.price,
        available_quantity=request.available_quantity,
        product_url=request.product_url,
        category_id=request.category_id,
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product

@product_router.get("/search", response_model=list[ProductRead])
def search_products(
    name: Optional[str] = Query(default=None, description="Search by product name"),
    category: Optional[str] = Query(default=None, description="Search by category name"),
    db: Session = Depends(get_db),
):
    query = db.query(Product).join(Product.category)

    if name:
        query = query.filter(Product.product_name.ilike(f"%{name}%"))

    if category:
        query = query.filter(Category.category_name.ilike(f"%{category}%"))

    results = query.all()

    if not results:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No products found matching the given filters",
        )

    return results


@product_router.get("/{id}", response_model=ProductRead)
def get_product(id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == id).first()

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with id {id} not found",
        )

    return product

