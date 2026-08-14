from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db.base import get_db
from models.cart import Cart

from schemas.cart_schema import CartRead, CartRegister, CartUpdate
from utils.auth import get_current_user
from models.user import User

cart_router = APIRouter(prefix="/api/cart", tags=["Cart"])



#update the cart
@cart_router.post("/add", response_model=CartRead, status_code=status.HTTP_201_CREATED)
def add_to_cart(
    cart: CartRegister,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing = db.query(Cart).filter(
        Cart.user_id == current_user.id,           
        Cart.product_id == cart.product_id
    ).first()

    if existing:
        existing.quantity += cart.quantity
        db.commit()
        db.refresh(existing)
        return existing

    new_item = Cart(
        user_id=current_user.id,                  
        product_id=cart.product_id,
        quantity=cart.quantity
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item


#get the list
@cart_router.get("/{user_id}", response_model=list[CartRead])
def get_user_cart(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    
    cart_items = db.query(Cart).filter(Cart.user_id == current_user.id).all()
    return cart_items                             


#delete
@cart_router.delete("/remove/{cart_item_id}", status_code=status.HTTP_200_OK)
def remove_from_cart(
    cart_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    item = db.query(Cart).filter(
        Cart.id == cart_item_id,
        Cart.user_id == current_user.id          
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    db.delete(item)
    db.commit()
    return {"message": "Item removed from cart"}


#update
@cart_router.put("/update/{cart_item_id}", response_model=CartRead)
def update_cart_quantity(
    cart_item_id: int,
    cart_update: CartUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    item = db.query(Cart).filter(
        Cart.id == cart_item_id,
        Cart.user_id == current_user.id           
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    item.quantity = cart_update.quantity
    db.commit()
    db.refresh(item)
    return item
