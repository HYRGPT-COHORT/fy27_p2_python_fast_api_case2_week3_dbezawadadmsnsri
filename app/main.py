from fastapi import FastAPI
from fastapi.params import Depends 
from sqlalchemy.orm import Session 
from db.base import Base,engine

from routers.user_router import user_api
from routers.category_router import category_router
from routers.product_router import product_router
from routers.cart_router import cart_router
from routers.order_router import order_router 

import models.user
import models.cart
import models.category
import models.order
import models.product

app=FastAPI(title="Online Shopping API",
    version="1.0.0",
    description="Backend API for products, carts, and orders.",
    )

@app.get('/')
def root():
    return {
        "message": "Online Shopping API is running",
    }

app.include_router(user_api)
app.include_router(category_router)
app.include_router(product_router)
app.include_router(cart_router)
app.include_router(order_router)

Base.metadata.create_all(engine)

 