from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import date, datetime
from decimal import Decimal

# Base
class FinancialGoalBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    target_amount: Decimal = Field(..., gt=0)
    deadline: Optional[date] = None

# Create
class FinancialGoalCreate(FinancialGoalBase):
    pass

# Update
class FinancialGoalUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    target_amount: Optional[Decimal] = Field(None, gt=0)
    deadline: Optional[date] = None

# Response (automático)
class FinancialGoalResponse(BaseModel):
    id: int
    name: str
    target_amount: Decimal
    current_amount: Decimal
    progress_percentage: float
    is_completed: bool
    deadline: Optional[date]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)