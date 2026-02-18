from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import UsersModel
from backend.schemas.recurring_transactions_schema import (
    RecurringTransactionCreate,
    RecurringTransactionUpdate,
    RecurringTransactionResponse,
)

from backend.services.recurring_transactions_service import (
    get_recurring_by_user,
    get_recurring_by_id,
    create_recurring_transaction,
    update_recurring_transaction,
    delete_recurring_transaction,
    generate_recurring_transaction_for_user,
)
from backend.dependencies.auth import get_current_user

router = APIRouter(
    prefix="/recurring-transactions",
    tags=["Recurring Transactions"],
)

@router.get("/", response_model=List[RecurringTransactionResponse])
def read_recurring_transactions(
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    return get_recurring_by_user(db, current_user.id)

@router.get("/{recurring_id}", response_model=RecurringTransactionResponse)
def read_recurring_transaction(
    recurring_id: int,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    recurring = get_recurring_by_id(db, recurring_id, current_user.id)

    if not recurring:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recurring transaction not found",
        )

    return recurring

@router.post(
    "/",
    response_model=RecurringTransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_recurring_transaction(
    data: RecurringTransactionCreate,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    return create_recurring_transaction(db, current_user.id, data)

@router.put("/{recurring_id}", response_model=RecurringTransactionResponse)
def update_existing_recurring_transaction(
    recurring_id: int,
    data: RecurringTransactionUpdate,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    recurring = get_recurring_by_id(db, recurring_id, current_user.id)

    if not recurring:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recurring transaction not found",
        )

    return update_recurring_transaction(db, recurring, data)

@router.delete("/{recurring_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_existing_recurring_transaction(
    recurring_id: int,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    recurring = get_recurring_by_id(db, recurring_id, current_user.id)

    if not recurring:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recurring transaction not found",
        )

    delete_recurring_transaction(db, recurring)
    return None

@router.post("/generate")
def generate_recurring(
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    generate_recurring_transaction_for_user(db, current_user.id)

    return {"message": "Recurring transactions generated successfully"}