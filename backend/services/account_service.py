from sqlalchemy.orm import Session
from sqlalchemy import func
from decimal import Decimal
from datetime import datetime
from zoneinfo import ZoneInfo

from backend.models import AccountModel, TransactionsModel, CategoriesModel
from backend.services.transactions_service import recompute_running_balance_for_user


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


def transfer_between_accounts(
    db: Session,
    user_id: int,
    from_account_id: int,
    to_account_id: int,
    amount: Decimal,
    transaction_date,
    description: str | None = "Transferência entre contas",
):
    if from_account_id == to_account_id:
        raise ValueError("A conta de origem e destino devem ser diferentes.")

    amount = Decimal(str(amount))
    if amount <= 0:
        raise ValueError("O valor da transferência deve ser maior que zero.")

    from_account = (
        db.query(AccountModel)
        .filter(AccountModel.id == from_account_id, AccountModel.user_id == user_id)
        .first()
    )
    if not from_account:
        raise ValueError("Conta de origem não encontrada.")

    to_account = (
        db.query(AccountModel)
        .filter(AccountModel.id == to_account_id, AccountModel.user_id == user_id)
        .first()
    )
    if not to_account:
        raise ValueError("Conta de destino não encontrada.")

    cat_out = (
        db.query(CategoriesModel)
        .filter(
            CategoriesModel.user_id == user_id,
            CategoriesModel.type == "expense",
            CategoriesModel.name.ilike("%Transferência Saída%"),
        )
        .first()
    )

    cat_in = (
        db.query(CategoriesModel)
        .filter(
            CategoriesModel.user_id == user_id,
            CategoriesModel.type == "income",
            CategoriesModel.name.ilike("%Transferência Entrada%"),
        )
        .first()
    )

    if not cat_out or not cat_in:
        raise ValueError(
            "Categorias de transferência não encontradas. "
            "Crie 'Transferência Saída' e 'Transferência Entrada' primeiro."
        )

    try:
        tx_out = TransactionsModel(
            user_id=user_id,
            account_id=from_account_id,
            category_id=cat_out.id,
            type="expense",
            amount=-abs(amount),
            running_balance=Decimal("0.00"),
            transaction_date=transaction_date,
            description=f"{description} (para {to_account.name})" if description else f"Transferência para {to_account.name}",
        )

        tx_in = TransactionsModel(
            user_id=user_id,
            account_id=to_account_id,
            category_id=cat_in.id,
            type="income",
            amount=abs(amount),
            running_balance=Decimal("0.00"),
            transaction_date=transaction_date,
            description=f"{description} (de {from_account.name})" if description else f"Transferência de {from_account.name}",
        )

        db.add(tx_out)
        db.add(tx_in)
        db.flush()

        recompute_running_balance_for_user(db, user_id)

        db.commit()
        db.refresh(tx_out)
        db.refresh(tx_in)

        return {
            "message": "Transferência realizada com sucesso.",
            "transfer_out_id": tx_out.id,
            "transfer_in_id": tx_in.id,
        }

    except Exception:
        db.rollback()
        raise