from sqlalchemy.orm import Session
from sqlalchemy import func
from decimal import Decimal
from datetime import datetime
from zoneinfo import ZoneInfo

from backend.models import AccountModel, TransactionsModel


def get_accounts_by_user(db: Session, user_id: int):
    return db.query(AccountModel).filter(AccountModel.user_id == user_id).all()


def get_account_by_id(db: Session, account_id: int, user_id: int):
    return (
        db.query(AccountModel)
        .filter(
            AccountModel.id == account_id,
            AccountModel.user_id == user_id,
        )
        .first()
    )


def create_account(db: Session, user_id: int, account_data):
    account = AccountModel(
        user_id=user_id,
        name=account_data.name,
        type=account_data.type,
        initial_balance=account_data.initial_balance,
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return account


def update_account(db: Session, account: AccountModel, update_data):
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(account, field, value)

    db.commit()
    db.refresh(account)

    return account


def delete_account(db: Session, account: AccountModel):
    db.delete(account)
    db.commit()

def calculate_account_balance(db: Session, account: AccountModel):
    today = datetime.now(ZoneInfo("America/Sao_Paulo")).date()

    transactions_total = (
        db.query(func.coalesce(func.sum(TransactionsModel.amount), 0))
        .filter(
            TransactionsModel.account_id == account.id,
            TransactionsModel.transaction_date <= today,
        )
        .scalar()
    )

    return Decimal(account.initial_balance) + Decimal(transactions_total)