from pydantic import BaseModel, Field, ConfigDict
from enum import Enum
from typing import Optional
from datetime import date, datetime
from decimal import Decimal

class TransactionType(str, Enum):
    income = "income"
    expense = "expense"

class TransactionBase(BaseModel):
    account_id: int
    category_id: int
    amount: Decimal = Field(..., gt=0)
    transaction_date: date
    description: Optional[str] = Field(None, max_length=255)

class TransactionCreate(TransactionBase):
    pass

class TransactionUpdate(BaseModel):
    account_id: Optional[int] = None
    category_id: Optional[int] = None
    amount: Optional[Decimal] = Field(None, gt=0)
    transaction_date: Optional[date] = None
    description: Optional[str] = Field(None, max_length=255)

class TransactionResponse(BaseModel):
    id: int
    account_name: str
    category_name: str
    type: TransactionType
    amount: Decimal
    running_balance: Decimal
    transaction_date: date
    description: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)