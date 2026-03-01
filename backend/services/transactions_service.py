from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from decimal import Decimal
from sqlalchemy import func

from backend.models import (
    TransactionsModel,
    AccountModel,
    CategoriesModel,
)

def _normalize_signed_amount(value: Decimal, tx_type: str) -> Decimal:
    """Armazena amount sempre com sinal coerente: income=+ ; expense=-"""
    value = Decimal(value)
    if tx_type == "expense":
        return -abs(value)
    return abs(value)

def recompute_running_balance_for_user(db: Session, user_id: int) -> None:
    # saldo inicial consolidado = soma initial_balance de todas as contas do usuário
    initial_total = db.query(func.coalesce(func.sum(AccountModel.initial_balance), 0))\
        .filter(AccountModel.user_id == user_id)\
        .scalar()

    running = Decimal(str(initial_total))

    txs = (
        db.query(TransactionsModel)
        .filter(TransactionsModel.user_id == user_id)
        .order_by(
            TransactionsModel.transaction_date.asc(),
            TransactionsModel.created_at.asc(),
            TransactionsModel.id.asc(),
        )
        .all()
    )

    for t in txs:
        # t.amount já está com sinal (income + / expense -)
        running += Decimal(str(t.amount))
        t.running_balance = running

def get_transactions_by_user(db: Session, user_id: int):
    return (
        db.query(TransactionsModel)
        .filter(TransactionsModel.user_id == user_id)
        .order_by(
            TransactionsModel.transaction_date.desc(),
            TransactionsModel.created_at.desc(),
            TransactionsModel.id.desc(),
        )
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")

    category = db.query(CategoriesModel).filter(
        CategoriesModel.id == transaction_data.category_id,
        CategoriesModel.user_id == user_id,
    ).first()

    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    tx_type = category.type  # automático pela categoria

    signed_amount = _normalize_signed_amount(Decimal(transaction_data.amount), tx_type)

    transaction = TransactionsModel(
        user_id=user_id,
        account_id=transaction_data.account_id,
        category_id=transaction_data.category_id,
        type=tx_type,
        amount=signed_amount,
        running_balance=Decimal("0.00"),  # placeholder (será recalculado)
        transaction_date=transaction_data.transaction_date,
        description=transaction_data.description,
    )

    db.add(transaction)
    db.flush()  # garante ID e que a tx está na sessão

    recompute_running_balance_for_user(db, user_id)

    db.commit()
    db.refresh(transaction)
    return transaction

def update_transaction(db: Session, transaction, update_data, user_id: int):
    data = update_data.model_dump(exclude_unset=True)

    if "account_id" in data and data["account_id"] is not None:
        account = db.query(AccountModel).filter(
            AccountModel.id == data["account_id"],
            AccountModel.user_id == user_id,
        ).first()
        if not account:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
        transaction.account_id = data["account_id"]

    if "category_id" in data and data["category_id"] is not None:
        category = db.query(CategoriesModel).filter(
            CategoriesModel.id == data["category_id"],
            CategoriesModel.user_id == user_id,
        ).first()
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        transaction.category_id = data["category_id"]
        transaction.type = category.type  # atualiza type

        # se mudou o tipo e NÃO mandou amount novo, normaliza o sinal do amount existente
        transaction.amount = _normalize_signed_amount(transaction.amount, transaction.type)

    if "amount" in data and data["amount"] is not None:
        transaction.amount = _normalize_signed_amount(Decimal(data["amount"]), transaction.type)

    if "transaction_date" in data and data["transaction_date"] is not None:
        transaction.transaction_date = data["transaction_date"]

    if "description" in data:
        transaction.description = data["description"]

    db.flush()

    recompute_running_balance_for_user(db, user_id)

    db.commit()
    db.refresh(transaction)
    return transaction

def delete_transaction(db: Session, transaction, user_id: int):
    db.delete(transaction)
    db.flush()

    recompute_running_balance_for_user(db, user_id)

    db.commit()