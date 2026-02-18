from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from decimal import Decimal
from datetime import date, timedelta

from backend.models import (
    RecurringTransactionsModel,
    AccountModel,
    CategoriesModel,
    TransactionsModel,
)

def get_recurring_by_user(db: Session, user_id: int):
    return (
        db.query(RecurringTransactionsModel)
        .filter(RecurringTransactionsModel.user_id == user_id)
        .order_by(RecurringTransactionsModel.created_at.desc())
        .all()
    )

def get_recurring_by_id(db: Session, recurring_id: int, user_id: int):
    return (
        db.query(RecurringTransactionsModel)
        .filter(
            RecurringTransactionsModel.id == recurring_id,
            RecurringTransactionsModel.user_id == user_id,
        )
        .first()
    )

def create_recurring_transaction(db: Session, user_id: int, data):
    account = db.query(AccountModel).filter(
        AccountModel.id == data.account_id,
        AccountModel.user_id == user_id,
    ).first()

    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    category = db.query(CategoriesModel).filter(
        CategoriesModel.id == data.category_id,
        CategoriesModel.user_id == user_id,
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    if category.type != data.type:
        raise HTTPException(
            status_code=400,
            detail="Transaction type does not match category type",
        )

    recurring = RecurringTransactionsModel(
        user_id=user_id,
        account_id=data.account_id,
        category_id=data.category_id,
        type=data.type,
        amount=data.amount,
        frequency=data.frequency,
        start_date=data.start_date,
        end_date=data.end_date,
        description=data.description,
        is_active=data.is_active,
    )

    db.add(recurring)
    db.commit()
    db.refresh(recurring)

    return recurring

def update_recurring_transaction(db: Session, recurring, update_data):
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(recurring, field, value)

    db.commit()
    db.refresh(recurring)

    return recurring

def delete_recurring_transaction(db: Session, recurring):
    db.delete(recurring)
    db.commit()

def generate_recurring_transaction_for_user(db: Session, user_id: int):
    today = date.today()

    recurring_list = db.query(RecurringTransactionsModel).filter(
        RecurringTransactionsModel.user_id == user_id,
        RecurringTransactionsModel.is_active == True,
    ).all()

    for recurring in recurring_list:

        # ainda não começou
        if recurring.start_date > today:
            continue

        # já terminou
        if recurring.end_date and recurring.end_date < today:
            continue

        # evita gerar duplicado no mesmo dia
        existing_transaction = db.query(TransactionsModel).filter(
            TransactionsModel.user_id == user_id,
            TransactionsModel.description == recurring.description,
            TransactionsModel.transaction_date == today,
            TransactionsModel.account_id == recurring.account_id,
            TransactionsModel.category_id == recurring.category_id,
        ).first()

        if existing_transaction:
            continue

        should_generate = False

        # Lógica de frequência
        if recurring.frequency == "daily":
            should_generate = True

        elif recurring.frequency == "weekly":
            if today.weekday() == recurring.start_date.weekday():
                should_generate = True

        elif recurring.frequency == "monthly":
            if today.day == recurring.start_date.day:
                should_generate = True

        elif recurring.frequency == "yearly":
            if (
                today.day == recurring.start_date.day
                and today.month == recurring.start_date.month
            ):
                should_generate = True

        if not should_generate:
            continue

        amount = Decimal(recurring.amount)

        if recurring.type == "expense":
            amount = -abs(amount)
        else:
            amount = abs(amount)

        transaction = TransactionsModel(
            user_id=user_id,
            account_id=recurring.account_id,
            category_id=recurring.category_id,
            type=recurring.type,
            amount=amount,
            transaction_date=today,
            description=recurring.description,
        )

        db.add(transaction)

    db.commit()