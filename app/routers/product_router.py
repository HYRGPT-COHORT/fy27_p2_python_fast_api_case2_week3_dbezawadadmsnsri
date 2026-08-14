from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.base import get_db
from models.product import Product
from models.order import OrderDetail
from schemas.product_schema import ProductRead, ProductRegister, ProductUpdate
from utils.auth import get_current_admin
from utils.logger import get_logger
from models.user import User

logger = get_logger(__name__)  

product_router = APIRouter(prefix="/api/products", tags=["Products"])


@product_router.post("/create/", response_model=ProductRead, status_code=status.HTTP_201_CREATED, summary="Create Product")
async def create_product(
    product: ProductRegister,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    logger.info(f"Admin id={current_admin.id} is creating product: '{product.product_name}'")

    existing = db.query(Product).filter(
        Product.product_name == product.product_name
    ).first()
    if existing:
        logger.warning(f"Product already exists: '{product.product_name}'")
        raise HTTPException(status_code=400, detail="Product already exists")

    new_product = Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    logger.info(f"Product created: '{new_product.product_name}' id={new_product.id} by admin_id={current_admin.id}")
    return new_product


@product_router.put("/update/{product_id}", response_model=ProductRead, summary="Update Product")
async def update_product(
    product_id: int,
    updated_data: ProductUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    logger.info(f"Admin id={current_admin.id} is updating product id={product_id}")

    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        logger.warning(f"Product not found: id={product_id}")
        raise HTTPException(status_code=404, detail="Product not found")

    update_fields = updated_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    logger.info(f"Product updated: '{product.product_name}' id={product_id} by admin_id={current_admin.id}")
    return product


@product_router.delete("/delete/{product_id}", status_code=status.HTTP_200_OK, summary="Delete Product")
async def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    logger.info(f"Admin id={current_admin.id} is deleting product id={product_id}")

    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        logger.warning(f"Product not found: id={product_id}")
        raise HTTPException(status_code=404, detail="Product not found")

    linked_orders = db.query(OrderDetail).filter(
        OrderDetail.product_id == product_id
    ).first()
    if linked_orders:
        logger.warning(f"Delete blocked — product id={product_id} is linked to existing orders")
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete '{product.product_name}' — it is part of existing orders."
        )

    product_name = product.product_name   
    db.delete(product)
    db.commit()

  
    logger.info(f"Product deleted: '{product_name}' id={product_id} by admin_id={current_admin.id}")
    return {"message": f"Product '{product_name}' deleted successfully"}



@product_router.get("/list/", response_model=list[ProductRead], summary="List Products")
async def list_products(db: Session = Depends(get_db)):
    logger.info("Fetching all products")
    return db.query(Product).all()


@product_router.get("/search", response_model=list[ProductRead], summary="Search Products")
async def search_products(query: str, db: Session = Depends(get_db)):
    logger.info(f"Searching products with query: '{query}'")
    return db.query(Product).filter(
        Product.product_name.ilike(f"%{query}%")
    ).all()


@product_router.get("/{id}", response_model=ProductRead, summary="Get Product")
async def get_product(id: int, db: Session = Depends(get_db)):
    logger.info(f"Fetching product id={id}")
    product = db.query(Product).filter(Product.id == id).first()
    if not product:
        logger.warning(f"Product not found: id={id}")
        raise HTTPException(status_code=404, detail="Product not found")
    return product
