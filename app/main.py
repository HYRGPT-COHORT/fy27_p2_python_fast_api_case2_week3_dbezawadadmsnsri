from fastapi import FastAPI
from fastapi import Depends
from sqlalchemy.orm import Session 
from db.base import Base,engine


from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from fastapi import FastAPI, Request

from routers.user_router import user_api
from routers.category_router import category_router
from routers.product_router import product_router
from routers.cart_router import cart_router
from routers.order_router import order_router 


from utils.logger import get_logger

import models.user
import models.cart
import models.category
import models.order
import models.product


logger = get_logger(__name__)


app=FastAPI(title="Online Shopping API",
    version="1.0.0",
    description="Backend API for products, carts, and orders.",
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error on {request.method} {request.url} | {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please try again later."}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(f"Validation error on {request.url} | {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "message": "Invalid input data"}
    )


@app.exception_handler(SQLAlchemyError)
async def db_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.error(f"Database error on {request.url} | {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "A database error occurred."}
    )





@app.get('/')
async def root():
    return { 
        "message": "Online Shopping API is running",
    }


app.include_router(user_api)
app.include_router(category_router)
app.include_router(product_router)
app.include_router(cart_router)
app.include_router(order_router)


Base.metadata.create_all(engine)

 