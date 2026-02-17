from pydantic import BaseModel, Field
from decimal import Decimal
from enum import Enum
from datetime import datetime
from typing import Optional

# Enum de tipo de conta
class AccountType(str, Enum):
    checking = "Conta Corrente"
    savings = "Poupança"
    credit_card = "Cartão de Crédito"
    investment = "Investimento"
    cash = "Dinheiro físico"

# Base
class AccountBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    type: AccountType
    initial_balance: Decimal = Field(..., ge=0)

# Create
class AccountCreate(AccountBase):
    pass

# Update
class AccountUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    type: Optional[AccountType] = None

# Response
class AccountResponse(AccountBase):
    id: int
    current_balance: Decimal
    created_at: datetime

    class Config:
        from_attributes = True