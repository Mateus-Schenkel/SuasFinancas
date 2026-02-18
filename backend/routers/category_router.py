from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import UsersModel
from backend.schemas.category_schema import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
)
from backend.services.category_service import (
    get_categories_by_user,
    get_category_by_id,
    create_category,
    update_category,
    delete_category,
)
from backend.dependencies.auth import get_current_user


router = APIRouter(
    prefix="/categories",
    tags=["Categories"],
)

@router.get("/", response_model=List[CategoryResponse])
def read_categories(
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    return get_categories_by_user(db, current_user.id)

@router.get("/{category_id}", response_model=CategoryResponse)
def read_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    category = get_category_by_id(db, category_id, current_user.id)

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    return category

@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_new_category(
    category: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    return create_category(db, current_user.id, category)

@router.put("/{category_id}", response_model=CategoryResponse)
def update_existing_category(
    category_id: int,
    category_data: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    category = get_category_by_id(db, category_id, current_user.id)

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    return update_category(db, category, category_data)

@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_existing_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    category = get_category_by_id(db, category_id, current_user.id)

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    delete_category(db, category)

    return None