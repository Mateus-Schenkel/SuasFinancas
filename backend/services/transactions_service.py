from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from decimal import Decimal

from backend.models import (
    TransactionsModel,
    AccountModel,
    CategoriesModel,
)

def get_transactions_by_user(db: Session, user_id: int):
    return (
        db.query(TransactionsModel)
        .filter(TransactionsModel.user_id == user_id)
        .order_by(TransactionsModel.transaction_date.desc())
        .all()
    )

def get_transaction_by_id(db: Session, transaction_id: int, user_id: int):
    return (
        db.query(TransactionsModel)
        .filter(
            TransactionsModel.id == transaction_id,
            TransactionsModel.user_id == user_id,
        )
        .first()
    )

def create_transaction(db: Session, user_id: int, transaction_data):
    account = db.query(AccountModel).filter(
        AccountModel.id == transaction_data.account_id,
        AccountModel.user_id == user_id,
    ).first()

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    category = db.query(CategoriesModel).filter(
        CategoriesModel.id == transaction_data.category_id,
        CategoriesModel.user_id == user_id,
    ).first()

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    if category.type != transaction_data.type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Transaction type does not match category type",
        )

    amount = Decimal(transaction_data.amount)

    if transaction_data.type == "expense":
        amount = -amount

    transaction = TransactionsModel(
        user_id=user_id,
        account_id=transaction_data.account_id,
        category_id=transaction_data.category_id,
        type=transaction_data.type,
        amount=amount,
        transaction_date=transaction_data.transaction_date,
        description=transaction_data.description,
    )

    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    return transaction

def update_transaction(db: Session, transaction, update_data):
    for field, value in update_data.model_dump(exclude_unset=True).items():
        if field == "amount" and value is not None:
            value = Decimal(value)

            if transaction.type == "expense":
                value = -value

        setattr(transaction, field, value)

    db.commit()
    db.refresh(transaction)

    return transaction

def delete_transaction(db: Session, transaction):
    db.delete(transaction)
    db.commit()