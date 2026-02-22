from datetime import datetime
from typing import Optional
import re

from pydantic import BaseModel, EmailStr, Field, field_validator


SPECIAL_CHARS_REGEX = r"[!@#$%^&*(),.?\":{}|<>]"


def validate_password_rules(password: str) -> str:
    # bcrypt limit
    if len(password.encode("utf-8")) > 72:
        raise ValueError("Senha muito longa (máximo 72 bytes).")

    if len(password) < 6:
        raise ValueError("A senha deve ter pelo menos 6 caracteres.")

    if not re.search(r"[A-Z]", password):
        raise ValueError("A senha deve conter pelo menos 1 letra maiúscula.")

    if not re.search(r"[0-9]", password):
        raise ValueError("A senha deve conter pelo menos 1 número.")

    if not re.search(SPECIAL_CHARS_REGEX, password):
        raise ValueError("A senha deve conter pelo menos 1 caractere especial.")

    return password


# Base
class UserBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    email: EmailStr


# Create (registro)
class UserCreate(UserBase):
    password: str = Field(...)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        return validate_password_rules(v)


# Login
class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(...)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        # se você quiser exigir as regras fortes também no login:
        return validate_password_rules(v)

        # se você NÃO quiser exigir no login (só no cadastro), use:
        # if len(v.encode("utf-8")) > 72:
        #     raise ValueError("Senha muito longa (máximo 72 bytes).")
        # if len(v) < 6:
        #     raise ValueError("A senha deve ter pelo menos 6 caracteres.")
        # return v


# Update
class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return validate_password_rules(v)


# Response (NUNCA retorna senha)
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True  # Pydantic v2