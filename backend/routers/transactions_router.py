from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import UsersModel
from backend.schemas.transaction_schema import (
    TransactionCreate,
    TransactionUpdate,
    TransactionResponse,
)
from backend.services.transactions_service import (
    get_transactions_by_user,
    get_transaction_by_id,
    create_transaction,
    update_transaction,
    delete_transaction,
)
from backend.dependencies.auth import get_current_user


router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
)

@router.get("/", response_model=List[TransactionResponse])
def read_transactions(
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    transactions = get_transactions_by_user(db, current_user.id)

    return [
        TransactionResponse(
            id=t.id,
            account_name=t.account.name,
            category_name=t.category.name,
            type=t.type,
            amount=abs(t.amount),
            running_balance=t.running_balance, # alterei aqui
            transaction_date=t.transaction_date,
            description=t.description,
            created_at=t.created_at,
        )
        for t in transactions
    ]

@router.get("/{transaction_id}", response_model=TransactionResponse)
def read_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    transaction = get_transaction_by_id(
        db, transaction_id, current_user.id
    )

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    return TransactionResponse(
        id=transaction.id,
        account_name=transaction.account.name,
        category_name=transaction.category.name,
        type=transaction.type,
        amount=abs(transaction.amount),
        running_balance=transaction.running_balance, # alterei aqui
        transaction_date=transaction.transaction_date,
        description=transaction.description,
        created_at=transaction.created_at,
    )

@router.post(
    "/",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_transaction(
    transaction: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    new_transaction = create_transaction(
        db, current_user.id, transaction
    )

    return TransactionResponse(
        id=new_transaction.id,
        account_name=new_transaction.account.name,
        category_name=new_transaction.category.name,
        type=new_transaction.type,
        amount=abs(new_transaction.amount),
        running_balance=new_transaction.running_balance, # alterei aqui
        transaction_date=new_transaction.transaction_date,
        description=new_transaction.description,
        created_at=new_transaction.created_at,
    )

@router.put("/{transaction_id}", response_model=TransactionResponse)
def update_existing_transaction(
    transaction_id: int,
    transaction_data: TransactionUpdate,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    transaction = get_transaction_by_id(
        db, transaction_id, current_user.id
    )

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    updated_transaction = update_transaction(
    db, transaction, transaction_data, current_user.id
)

    return TransactionResponse(
        id=updated_transaction.id,
        account_name=updated_transaction.account.name,
        category_name=updated_transaction.category.name,
        type=updated_transaction.type,
        amount=abs(updated_transaction.amount),
        running_balance=updated_transaction.running_balance, # alterei aqui
        transaction_date=updated_transaction.transaction_date,
        description=updated_transaction.description,
        created_at=updated_transaction.created_at,
    )

@router.delete(
    "/{transaction_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_existing_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    transaction = get_transaction_by_id(
        db, transaction_id, current_user.id
    )

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    delete_transaction(db, transaction,current_user.id)

    return None