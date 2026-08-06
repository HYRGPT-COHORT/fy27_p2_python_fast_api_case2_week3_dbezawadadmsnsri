from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload      

from db.base import get_db
from models.cart import Cart
from models.user import User
from models.product import Product
from schemas.cart_schema import CartItemCreate, CartItemRead, CartItemUpdate, CartItemDeleteResponse


cart_router = APIRouter(
    prefix="/api/cart",
    tags=["Cart"],
)


@cart_router.post("/add", response_model=CartItemRead, status_code=status.HTTP_201_CREATED)
def add_to_cart(payload: CartItemCreate, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.id == payload.user_id).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"User with id {payload.user_id} not found")

    product = db.query(Product).filter(Product.id == payload.product_id).first()
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Product with id {payload.product_id} not found")

    existing = db.query(Cart).options(joinedload(Cart.product)).filter(   
        Cart.user_id == payload.user_id,
        Cart.product_id == payload.product_id
    ).first()

    if existing:
        existing.quantity += payload.quantity
        db.commit()
        db.refresh(existing)
        db.query(Cart).options(joinedload(Cart.product)).filter(Cart.id == existing.id).first()
        return existing

    new_item = Cart(user_id=payload.user_id, product_id=payload.product_id, quantity=payload.quantity)
    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    return db.query(Cart).options(joinedload(Cart.product)).filter(Cart.id == new_item.id).first()


@cart_router.get("/{user_id}", response_model=list[CartItemRead])
def get_user_cart(user_id: int, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"User with id {user_id} not found")
    cart_items = db.query(Cart).options(joinedload(Cart.product)).filter(Cart.user_id == user_id).all()
    if not cart_items:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"No cart items found for user {user_id}")

    return cart_items


@cart_router.delete("/remove/{cart_item_id}", response_model=CartItemDeleteResponse, status_code=status.HTTP_200_OK)
def remove_from_cart(cart_item_id: int, db: Session = Depends(get_db)):

    cart_item = db.query(Cart).filter(Cart.id == cart_item_id).first()
    if cart_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Cart item with id {cart_item_id} not found")

    db.delete(cart_item)
    db.commit()
    return {"message": f"Cart item {cart_item_id} removed successfully"}


@cart_router.put("/update/{cart_item_id}", response_model=CartItemRead)
def update_cart_quantity(cart_item_id: int, payload: CartItemUpdate, db: Session = Depends(get_db)):

    cart_item = db.query(Cart).options(joinedload(Cart.product)).filter(  
        Cart.id == cart_item_id
    ).first()
    if cart_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Cart item with id {cart_item_id} not found")

    cart_item.quantity = payload.quantity
    db.commit()
    db.refresh(cart_item)

    return db.query(Cart).options(joinedload(Cart.product)).filter(Cart.id == cart_item_id).first()
