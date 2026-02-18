from pydantic import BaseModel, Field, ConfigDict
from enum import Enum
from typing import Optional
from datetime import date, datetime
from decimal import Decimal

# Tipo da transação
class TransactionType(str, Enum):
    income = "income"
    expense = "expense"

# Frequência
class RecurrenceFrequency(str, Enum):
    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"
    yearly = "yearly"

# Base
class RecurringTransactionBase(BaseModel):
    account_id: int
    category_id: int
    type: TransactionType
    amount: Decimal = Field(..., gt=0)
    frequency: RecurrenceFrequency
    start_date: date
    end_date: Optional[date] = None
    description: Optional[str] = Field(None, max_length=255)
    is_active: bool = True

# Create
class RecurringTransactionCreate(RecurringTransactionBase):
    pass

# Update
class RecurringTransactionUpdate(BaseModel):
    account_id: Optional[int] = None
    category_id: Optional[int] = None
    type: Optional[TransactionType] = None
    amount: Optional[Decimal] = Field(None, gt=0)
    frequency: Optional[RecurrenceFrequency] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None

# Response
class RecurringTransactionResponse(RecurringTransactionBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)