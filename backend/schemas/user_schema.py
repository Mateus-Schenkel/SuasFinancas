from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

# Base
class UserBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    email: EmailStr

# Create (registro)
class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

# Login
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Update
class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=6)

# Response (NUNCA retorna senha)
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True  # Pydantic v2