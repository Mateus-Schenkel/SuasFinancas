from backend.database import Base
from sqlalchemy import (Column, DateTime, ForeignKey, Index, Integer,
                        Numeric, Date, String, text)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from decimal import Decimal

class TransactionsModel(Base):
    __tablename__ = "transactions"  # esse será o nome da tabela

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False,
    )
    account_id = Column(
        Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False,
    )
    category_id = Column(
        Integer, ForeignKey("categories.id", ondelete="CASCADE"), nullable=False,
    )
    goal_id = Column(
        Integer, ForeignKey("financial_goals.id", ondelete="SET NULL"), nullable=True,
    )
    type = Column(String, nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    running_balance = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"),
    server_default=text("0")
)
    description = Column(String)
    transaction_date = Column(Date, nullable=False) 
    created_at = Column(DateTime(timezone=True), default=func.now())

    user = relationship("UsersModel", back_populates="transactions")
    category = relationship("CategoriesModel")
    goal = relationship("FinancialGoalsModel")
    account = relationship("AccountModel", back_populates="transactions")
    
    __table_args__ = (
        Index("ix_transactions_user_date", "user_id", "transaction_date"),
    )