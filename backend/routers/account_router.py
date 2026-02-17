from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import AccountsModel, UsersModel
from backend.schemas.account_schema import (
    AccountCreate,
    AccountUpdate,
    AccountResponse,
)
from backend.services.account_service import (
    get_accounts_by_user,
    get_account_by_id,
    create_account,
    update_account,
    delete_account,
    calculate_account_balance,
)
from backend.dependencies.auth import get_current_user


router = APIRouter(
    prefix="/accounts",
    tags=["Accounts"],
)

@router.get("/", response_model=List[AccountResponse])
def read_accounts(
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    accounts = get_accounts_by_user(db, current_user.id)

    response = []

    for account in accounts:
        current_balance = calculate_account_balance(db, account)

        response.append(
            AccountResponse(
                id=account.id,
                name=account.name,
                type=account.type,
                initial_balance=account.initial_balance,
                current_balance=current_balance,
                created_at=account.created_at,
            )
        )

    return response

@router.get("/", response_model=List[AccountResponse])
def read_accounts(
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    accounts = get_accounts_by_user(db, current_user.id)

    response = []

    for account in accounts:
        current_balance = calculate_account_balance(db, account)

        response.append(
            AccountResponse(
                id=account.id,
                name=account.name,
                type=account.type,
                initial_balance=account.initial_balance,
                current_balance=current_balance,
                created_at=account.created_at,
            )
        )

    return response

@router.get("/{account_id}", response_model=AccountResponse)
def read_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    account = get_account_by_id(db, account_id, current_user.id)

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    current_balance = calculate_account_balance(db, account)

    return AccountResponse(
        id=account.id,
        name=account.name,
        type=account.type,
        initial_balance=account.initial_balance,
        current_balance=current_balance,
        created_at=account.created_at,
    )

@router.post("/", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_new_account(
    account: AccountCreate,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    db_account = create_account(db, current_user.id, account)

    return AccountResponse(
        id=db_account.id,
        name=db_account.name,
        type=db_account.type,
        initial_balance=db_account.initial_balance,
        current_balance=db_account.initial_balance,
        created_at=db_account.created_at,
    )

@router.put("/{account_id}", response_model=AccountResponse)
def update_existing_account(
    account_id: int,
    account_data: AccountUpdate,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    account = get_account_by_id(db, account_id, current_user.id)

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    updated_account = update_account(db, account, account_data)
    current_balance = calculate_account_balance(db, updated_account)

    return AccountResponse(
        id=updated_account.id,
        name=updated_account.name,
        type=updated_account.type,
        initial_balance=updated_account.initial_balance,
        current_balance=current_balance,
        created_at=updated_account.created_at,
    )

@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_existing_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    account = get_account_by_id(db, account_id, current_user.id)

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    delete_account(db, account)

    return None