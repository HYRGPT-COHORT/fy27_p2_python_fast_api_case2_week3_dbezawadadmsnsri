from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.orm import Session

from db.base import get_db
from models.order import Order, OrderDetail
from models.cart import Cart
from models.product import Product
from schemas.order_schema import OrderRead
from utils.auth import get_current_user
from models.user import User
from utils.logger import get_logger

logger = get_logger(__name__)

order_router = APIRouter(prefix="/api/orders", tags=["Orders"])


def log_order_background(user_id: int, order_id: int, total: float):
    logger.info(
        f"[BACKGROUND] Order placed | user_id={user_id} | "
        f"order_id={order_id} | total=₹{total}"
    )



@order_router.post("/checkout", status_code=status.HTTP_201_CREATED, summary="Checkout")
async def checkout(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"Checkout initiated by user_id={current_user.id}")

    cart_items = db.query(Cart).filter(Cart.user_id == current_user.id).all()
    if not cart_items:
        logger.warning(f"Checkout failed — empty cart for user_id={current_user.id}")
        raise HTTPException(status_code=400, detail="Cart is empty")

    total_price = 0
    order_details = []

    for item in cart_items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product id {item.product_id} not found")
        if product.available_quantity < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for '{product.product_name}'"
            )
        total_price += product.price * item.quantity
        product.available_quantity -= item.quantity
        order_details.append(
            OrderDetail(product_id=item.product_id, quantity=item.quantity, price=product.price)
        )

    new_order = Order(user_id=current_user.id, total_price=total_price)
    db.add(new_order)
    db.flush()

    for detail in order_details:
        detail.order_id = new_order.id
        db.add(detail)

    db.query(Cart).filter(Cart.user_id == current_user.id).delete()
    db.commit()
    db.refresh(new_order)


    background_tasks.add_task(log_order_background, current_user.id, new_order.id, total_price)

    logger.info(f"Order #{new_order.id} created successfully for user_id={current_user.id}")
    return {"message": "Order placed successfully", "order_id": new_order.id, "total": total_price}



@order_router.get("/{user_id}", summary="Get Order History")
async def get_order_history(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"Order history requested for user_id={user_id} by user_id={current_user.id}")
    orders = db.query(Order).filter(Order.user_id == user_id).all()
    return orders



@order_router.get("/details/{order_id}", summary="Get Order Details")
async def get_order_details(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"Order detail requested | order_id={order_id} by user_id={current_user.id}")
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        logger.warning(f"Order not found | order_id={order_id}")
        raise HTTPException(status_code=404, detail="Order not found")
    return order
