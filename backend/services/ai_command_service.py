from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from backend.models import AccountModel, CategoriesModel
from backend.schemas.transaction_schema import TransactionCreate
from backend.schemas.category_schema import CategoryCreate

from backend.services.ai.command_orchestrator import interpret_user_command
from backend.services.ai.speech_service import transcribe_audio_file
from backend.services.transactions_service import create_transaction
from backend.services.category_service import create_category
from backend.services.account_service import transfer_between_accounts


def _normalize_text(value: str) -> str:
    return (value or "").strip().lower()


def _today_iso() -> str:
    return datetime.now(ZoneInfo("America/Sao_Paulo")).date().isoformat()


def _find_account_by_name(db: Session, user_id: int, account_name: str) -> AccountModel | None:
    if not account_name:
        return None

    accounts = (
        db.query(AccountModel)
        .filter(AccountModel.user_id == user_id)
        .all()
    )

    target = _normalize_text(account_name)

    # match exato primeiro
    for acc in accounts:
        if _normalize_text(acc.name) == target:
            return acc

    # match parcial depois
    for acc in accounts:
        if target in _normalize_text(acc.name):
            return acc

    return None


def _find_category_by_name(
    db: Session,
    user_id: int,
    category_name: str,
    category_type: str | None = None,
) -> CategoriesModel | None:
    if not category_name:
        return None

    query = db.query(CategoriesModel).filter(CategoriesModel.user_id == user_id)

    if category_type:
        query = query.filter(CategoriesModel.type == category_type)

    categories = query.all()
    target = _normalize_text(category_name)

    # match exato primeiro
    for cat in categories:
        if _normalize_text(cat.name) == target:
            return cat

    # match parcial depois
    for cat in categories:
        if target in _normalize_text(cat.name):
            return cat

    return None


def _build_transaction_payload(arguments: dict, account_id: int, category_id: int) -> TransactionCreate:
    tx_type = arguments["type"]
    amount = Decimal(str(arguments["amount"]))
    transaction_date = arguments.get("transaction_date") or _today_iso()
    description = arguments.get("description") or ""

    return TransactionCreate(
        account_id=account_id,
        category_id=category_id,
        type=tx_type,
        amount=amount,
        transaction_date=transaction_date,
        description=description,
    )


def _build_category_payload(arguments: dict) -> CategoryCreate:
    return CategoryCreate(
        name=(arguments.get("name") or "").strip(),
        type=arguments["type"],
    )


def _execute_create_transaction(db: Session, user_id: int, arguments: dict) -> dict:
    tx_type = arguments.get("type")
    account_name = arguments.get("account_name")
    category_name = arguments.get("category_name")

    if not tx_type:
        raise ValueError("A IA não informou o tipo do lançamento.")
    if not account_name:
        raise ValueError("A IA não informou a conta do lançamento.")
    if not category_name:
        raise ValueError("A IA não informou a categoria do lançamento.")
    if arguments.get("amount") is None:
        raise ValueError("A IA não informou o valor do lançamento.")

    account = _find_account_by_name(db, user_id, account_name)
    if not account:
        raise ValueError(f"Conta não encontrada: {account_name}")

    category = _find_category_by_name(db, user_id, category_name, tx_type)
    if not category:
        raise ValueError(f"Categoria não encontrada: {category_name}")

    payload = _build_transaction_payload(arguments, account.id, category.id)
    transaction = create_transaction(db=db, user_id=user_id, transaction_data=payload)

    return {
        "success": True,
        "action": "create_transaction",
        "message": "Lançamento criado com sucesso.",
        "data": {
            "transaction_id": transaction.id,
            "account": account.name,
            "category": category.name,
            "type": tx_type,
            "amount": str(arguments["amount"]),
            "transaction_date": payload.transaction_date.isoformat()
            if hasattr(payload.transaction_date, "isoformat")
            else str(payload.transaction_date),
            "description": payload.description,
        },
    }


def _execute_create_category(db: Session, user_id: int, arguments: dict) -> dict:
    name = (arguments.get("name") or "").strip()
    cat_type = arguments.get("type")

    if not name:
        raise ValueError("A IA não informou o nome da categoria.")
    if not cat_type:
        raise ValueError("A IA não informou o tipo da categoria.")

    existing = _find_category_by_name(db, user_id, name, cat_type)
    if existing and _normalize_text(existing.name) == _normalize_text(name):
        return {
            "success": True,
            "action": "create_category",
            "message": f"A categoria '{existing.name}' já existe.",
            "data": {
                "category_id": existing.id,
                "name": existing.name,
                "type": existing.type,
            },
        }

    payload = _build_category_payload(arguments)
    category = create_category(db=db, user_id=user_id, category_data=payload)

    return {
        "success": True,
        "action": "create_category",
        "message": "Categoria criada com sucesso.",
        "data": {
            "category_id": category.id,
            "name": category.name,
            "type": category.type,
        },
    }


def _execute_transfer_between_accounts(db: Session, user_id: int, arguments: dict) -> dict:
    from_account_name = arguments.get("from_account_name")
    to_account_name = arguments.get("to_account_name")
    amount = arguments.get("amount")
    transaction_date = arguments.get("transaction_date") or _today_iso()
    description = arguments.get("description") or "Transferência entre contas"

    if not from_account_name:
        raise ValueError("A IA não informou a conta de origem.")
    if not to_account_name:
        raise ValueError("A IA não informou a conta de destino.")
    if amount is None:
        raise ValueError("A IA não informou o valor da transferência.")

    from_account = _find_account_by_name(db, user_id, from_account_name)
    if not from_account:
        raise ValueError(f"Conta de origem não encontrada: {from_account_name}")

    to_account = _find_account_by_name(db, user_id, to_account_name)
    if not to_account:
        raise ValueError(f"Conta de destino não encontrada: {to_account_name}")

    result = transfer_between_accounts(
        db=db,
        user_id=user_id,
        from_account_id=from_account.id,
        to_account_id=to_account.id,
        amount=Decimal(str(amount)),
        transaction_date=transaction_date,
        description=description,
    )

    return {
        "success": True,
        "action": "transfer_between_accounts",
        "message": result.get("message", "Transferência realizada com sucesso."),
        "data": {
            "from_account": from_account.name,
            "to_account": to_account.name,
            "amount": str(amount),
            "transaction_date": transaction_date,
            "description": description,
            "transfer_out_id": result.get("transfer_out_id"),
            "transfer_in_id": result.get("transfer_in_id"),
        },
    }


def execute_ai_command(db: Session, user_id: int, user_text: str) -> dict:
    interpreted = interpret_user_command(user_text)

    if not interpreted["used_tool"]:
        return {
            "success": False,
            "action": None,
            "transcript": user_text,
            "message": interpreted["message"],
            "data": None,
        }

    tool_name = interpreted["tool_name"]
    arguments = interpreted["tool_arguments"] or {}

    if "transaction_date" in arguments and not arguments["transaction_date"]:
        arguments["transaction_date"] = _today_iso()

    if tool_name == "create_transaction":
        result = _execute_create_transaction(db, user_id, arguments)
    elif tool_name == "create_category":
        result = _execute_create_category(db, user_id, arguments)
    elif tool_name == "transfer_between_accounts":
        result = _execute_transfer_between_accounts(db, user_id, arguments)
    else:
        raise ValueError(f"Tool não suportada: {tool_name}")

    result["transcript"] = user_text
    result["interpreted_tool"] = {
        "name": tool_name,
        "arguments": arguments,
    }

    return result


def execute_ai_voice_command(db: Session, user_id: int, audio_file) -> dict:
    transcript = transcribe_audio_file(audio_file)
    result = execute_ai_command(db=db, user_id=user_id, user_text=transcript)
    result["transcript"] = transcript
    return result