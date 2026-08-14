from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.base import get_db
from models.user import User
from schemas.auth_schema import AuthLoginRequest, TokenResponse
from utils.auth import create_access_token, verify_password
from utils.logger import get_logger

logger = get_logger(__name__)

auth_router = APIRouter(
    prefix="/api/auth",
    tags=["Auth"],
)


@auth_router.post("/login", response_model=TokenResponse)
def login(payload: AuthLoginRequest, db: Session = Depends(get_db)):
    """
    Authenticate user and return a JWT access token.
    Passwords are verified against bcrypt hashes stored in the DB.
    """
    user = db.query(User).filter(User.email == payload.email).first()

    if user is None or not verify_password(payload.password, user.password):
        logger.warning("Failed login attempt for email=%s", payload.email)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid email or password",)

    token = create_access_token(data={"sub": str(user.id), "role": user.role})
    logger.info("User id=%s logged in successfully", user.id)

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        role=user.role,
    )
