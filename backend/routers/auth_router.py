from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas.user_schema import UserCreate, UserLogin, UserResponse
from backend.services.user_service import create_user
from backend.services.auth_service import (
    authenticate_user,
    create_access_token,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=201)
def register(user: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user)

@router.post("/login", status_code=200)
def login(user: UserLogin, db: Session = Depends(get_db)):
    authenticated_user = authenticate_user(
        db, user.email, user.password
    )

    token = create_access_token(authenticated_user.id)

    return {
        "access_token": token,
        "token_type": "bearer",
    }