from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas.user_schema import UserResponse, UserUpdate
from backend.models import UsersModel
from backend.services.user_service import update_user, delete_user
from backend.dependencies.auth import get_current_user

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

@router.get("/me", response_model=UserResponse)
def read_current_user(
    current_user: UsersModel = Depends(get_current_user),
):
    return current_user

@router.put("/me", response_model=UserResponse)
def update_current_user(
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    return update_user(db, current_user, user_data)

@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_current_user(
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    delete_user(db, current_user)
    return None
