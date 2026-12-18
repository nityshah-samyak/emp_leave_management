from typing import Annotated, List
from bson import ObjectId
from fastapi import Depends, HTTPException, status
from pymongo.database import Database

from src.db.database import db
from src.security import get_current_user  # Or move get_current_user right into this file

# 1. Reusable Database Dependency
def get_db() -> Database:
    return db

# 2. Reusable Role-Based Authorization Dependency
def require_role(allowed_roles: List[str]):
    def role_checker(current_user: Annotated[dict, Depends(get_current_user)]) -> dict:
        if current_user.get("role") not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role: {', '.join(allowed_roles)}",
            )
        return current_user
    return role_checker
