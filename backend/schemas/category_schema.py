from pydantic import BaseModel, Field, ConfigDict
from enum import Enum
from typing import Optional
from datetime import datetime

# Tipo da categoria
class CategoryType(str, Enum):
    income = "income"
    expense = "expense"

# Base
class CategoryBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    type: CategoryType

# Create
class CategoryCreate(CategoryBase):
    pass

# Update
class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    type: Optional[CategoryType] = None

# Response
class CategoryResponse(CategoryBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)