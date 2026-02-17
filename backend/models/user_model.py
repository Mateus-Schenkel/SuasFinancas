from database import Base
from sqlalchemy import (Column, Date, DateTime, ForeignKey, Index, Integer,
                        Numeric, String, UniqueConstraint)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

class UsersModel(Base):
    __tablename__ = "users"  # esse será o nome da tabela

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(
        DateTime(timezone=True), default=func.now(), onupdate=func.now()
    )

    accounts = relationship(
        "AccountsModel", back_populates="user", cascade="all, delete-orphan"
    )
    transactions = relationship(
        "TransactionsModel", back_populates="user", cascade="all, delete-orphan"
    )
    categories = relationship(
        "CategoriesModel", back_populates="user", cascade="all, delete-orphan"
    )
    financial_goals = relationship(
        "FinancialGoalsModel", back_populates="user", cascade="all, delete-orphan"
    )
    recurring_transactions = relationship(
        "RecurringTransactionsModel",
        back_populates="user",
        cascade="all, delete-orphan",
    )