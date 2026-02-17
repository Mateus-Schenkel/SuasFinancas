from pydantic import BaseModel, Field, ConfigDict
from enum import Enum
from typing import Optional
from datetime import date, datetime
from decimal import Decimal

# Tipo da transação
class TransactionType(str, Enum):
    income = "income"
    expense = "expense"

# Base
class TransactionBase(BaseModel):
    account_id: int
    category_id: int
    type: TransactionType
    amount: Decimal = Field(..., gt=0)
    transaction_date: date
    description: Optional[str] = Field(None, max_length=255)

# Create
class TransactionCreate(TransactionBase):
    pass

# Update
class TransactionUpdate(BaseModel):
    account_id: Optional[int] = None
    category_id: Optional[int] = None
    type: Optional[TransactionType] = None
    amount: Optional[Decimal] = Field(None, gt=0)
    transaction_date: Optional[date] = None
    description: Optional[str] = Field(None, max_length=255)

# Response
class TransactionResponse(BaseModel):
    id: int
    account_name: str
    category_name: str
    type: TransactionType
    amount: Decimal
    transaction_date: date
    description: Optional[str]
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)