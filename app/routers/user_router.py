from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.base import get_db
from models.user import User
from schemas.user_schema import (
    LoginResponse,
    UserCreate,
    UserLogin,
    UserResponse,
)


user_api = APIRouter( prefix="/api/users",tags=["Users"],)


@user_api.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    request: UserCreate,
    db: Session = Depends(get_db),
):
    existing_user = (
        db.query(User)
        .filter(User.email == request.email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered",
        )

    new_user = User(
        name=request.name,
        email=request.email,
        password=request.password,
        mobile=request.mobile,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@user_api.post(
    "/login",
    response_model=LoginResponse,
)
def login_user(
    request: UserLogin,
    db: Session = Depends(get_db),
):
    db_user = (
        db.query(User)
        .filter(User.email == request.email)
        .first()
    )

    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if db_user.password != request.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    return {
        "message": "Login successful",
        "user": db_user,
    }
