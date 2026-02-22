from backend.database import Base
from sqlalchemy import Column, DateTime, Integer, String, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

class UsersModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True, index=True)
    password_hash = Column(String, nullable=False)

    # ✅ Email verification
    is_email_verified = Column(Boolean, default=False, nullable=False)
    email_verification_token = Column(String, nullable=True, index=True)
    email_verification_expires = Column(DateTime(timezone=True), nullable=True)

    # ✅ Password reset
    reset_token = Column(String, nullable=True, index=True)
    reset_token_expires = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    accounts = relationship("AccountModel", back_populates="user", cascade="all, delete-orphan")
    transactions = relationship("TransactionsModel", back_populates="user", cascade="all, delete-orphan")
    categories = relationship("CategoriesModel", back_populates="user", cascade="all, delete-orphan")
    financial_goals = relationship("FinancialGoalsModel", back_populates="user", cascade="all, delete-orphan")
    recurring_transactions = relationship("RecurringTransactionsModel", back_populates="user", cascade="all, delete-orphan")