from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db.base import get_db

from models.category import Category
from schemas.category_schema import CategoryRead, CategoryRegister
from utils.auth import get_current_admin
from models.user import User

category_router = APIRouter(prefix="/api/categories", tags=["Categories"])



@category_router.post("/create/", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(
    category: CategoryRegister,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin) 
):
    existing = db.query(Category).filter(
        Category.category_name == category.category_name
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Category already exists")
    
    new_category = Category(**category.model_dump())
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category



@category_router.get("/list/", response_model=list[CategoryRead])
def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).all()
