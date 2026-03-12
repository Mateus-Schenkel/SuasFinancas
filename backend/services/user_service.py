from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from backend.models import UsersModel
from backend.services.auth_service import hash_password
from backend.services.category_service import create_default_categories

def get_user_by_id(db: Session, user_id: int):
    return db.query(UsersModel).filter(
        UsersModel.id == user_id
    ).first()

def get_user_by_email(db: Session, email: str):
    return db.query(UsersModel).filter(
        UsersModel.email == email
    ).first()

def create_user(db: Session, user_data):
    existing_user = get_user_by_email(db, user_data.email)

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    new_user = UsersModel(
        name=user_data.name,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    create_default_categories(db, new_user.id)

    return new_user

def update_user(db: Session, user: UsersModel, update_data):
    data = update_data.model_dump(exclude_unset=True)

    if "email" in data:
        existing_user = get_user_by_email(db, data["email"])
        if existing_user and existing_user.id != user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already in use",
            )

    if "password" in data:
        data["password_hash"] = hash_password(data.pop("password"))

    for field, value in data.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return user

def delete_user(db: Session, user: UsersModel):
    db.delete(user)
    db.commit()