from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from db.base import get_db
from models.cart import Cart
from models.user import User
from models.product import Product
from models.order import Order, OrderDetail
from schemas.order_schema import OrderCreate, CheckoutResponse, OrderRead


order_router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"],
)


#post place an order
@order_router.post("/checkout", response_model=CheckoutResponse, status_code=status.HTTP_201_CREATED)
def checkout(payload: OrderCreate, db: Session = Depends(get_db)):

    # 1 — Check user exists
    user = db.query(User).filter(User.id == payload.user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {payload.user_id} not found",
        )

    # 2 — Fetch cart items
    cart_items = db.query(Cart).filter(Cart.user_id == payload.user_id).all()
    if not cart_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cart is empty. Add items before checkout.",
        )

    # 3 — Validate products & calculate total
    total_amount = 0
    order_lines = []

    for item in cart_items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product with id {item.product_id} no longer exists",
            )
        line_total = product.price * item.quantity
        total_amount += line_total
        order_lines.append((item, product, line_total))

    # 4 — Create Order
    new_order = Order(
        user_id=payload.user_id,
        order_date=datetime.now(),
        payment_method=payload.payment_method,
        Total_amount=total_amount,
    )
    db.add(new_order)
    db.flush()

    # 5 — Create OrderDetails
    for item, product, line_total in order_lines:
        detail = OrderDetail(
            order_id=new_order.order_id,
            product_id=item.product_id,
            quantity=item.quantity,
            price=product.price,
        )
        db.add(detail)

    # 6 — Clear cart
    for item in cart_items:
        db.delete(item)

    db.commit()
    db.refresh(new_order)

    return {"message": "Order placed successfully ", "order": new_order}

#get order history

@order_router.get("/{user_id}", response_model=list[OrderRead])
def get_order_history(user_id: int, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found",
        )

    orders = db.query(Order).filter(Order.user_id == user_id).all()
    if not orders:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No orders found for user {user_id}",
        )

    return orders


#get order details
@order_router.get("/details/{order_id}", response_model=OrderRead)
def get_order_details(order_id: int, db: Session = Depends(get_db)):

    order = db.query(Order).filter(Order.order_id == order_id).first()
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with id {order_id} not found",
        )

    return order
