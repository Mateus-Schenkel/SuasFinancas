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

    tx_type = category.type  # <-- automático pela categoria

    amount = Decimal(transaction_data.amount)
    if tx_type == "expense":
        amount = -amount

    transaction = TransactionsModel(
        user_id=user_id,
        account_id=transaction_data.account_id,
        category_id=transaction_data.category_id,
        type=tx_type,  # <-- seta aqui
        amount=amount,
        transaction_date=transaction_data.transaction_date,
        description=transaction_data.description,
    )

    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    return transaction

def update_transaction(db: Session, transaction, update_data, user_id: int):
    data = update_data.model_dump(exclude_unset=True)

    # Se trocar account_id, valida ownership
    if "account_id" in data and data["account_id"] is not None:
        account = db.query(AccountModel).filter(
            AccountModel.id == data["account_id"],
            AccountModel.user_id == user_id,
        ).first()
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found",
            )
        transaction.account_id = data["account_id"]

    # Se trocar category_id, valida ownership e recalcula type
    if "category_id" in data and data["category_id"] is not None:
        category = db.query(CategoriesModel).filter(
            CategoriesModel.id == data["category_id"],
            CategoriesModel.user_id == user_id,
        ).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )
        transaction.category_id = data["category_id"]
        transaction.type = category.type  # <-- automático

    # Amount: sempre armazena com sinal coerente com transaction.type
    if "amount" in data and data["amount"] is not None:
        value = Decimal(data["amount"])
        if transaction.type == "expense":
            value = -value
        transaction.amount = value

    if "transaction_date" in data and data["transaction_date"] is not None:
        transaction.transaction_date = data["transaction_date"]

    if "description" in data:
        transaction.description = data["description"]

    db.commit()
    db.refresh(transaction)
    return transaction

def delete_transaction(db: Session, transaction):
    db.delete(transaction)
    db.commit()