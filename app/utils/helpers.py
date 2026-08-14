from fastapi import Depends, HTTPException, status
from models.user import User
from utils.auth import get_current_user


def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    """Dependency: allow only admin role."""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user


def get_current_support_or_admin(current_user: User = Depends(get_current_user)) -> User:
    """Dependency: allow admin or support roles."""
    if current_user.role not in ("admin", "support"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin or Support access required",
        )
    return current_user


def get_current_customer(current_user: User = Depends(get_current_user)) -> User:
    """Dependency: allow only customer role."""
    if current_user.role != "customer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Customer access required",
        )
    return current_user



def assert_owns_resource(current_user: User, resource_user_id: int) -> None:
    """
    Attribute-Based Access Control (ABAC):
    Raise 403 if the current user does not own the resource
    (unless they are an admin).
    """
    if current_user.role != "admin" and current_user.id != resource_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this resource",
        )
