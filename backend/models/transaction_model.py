from database import Base
from sqlalchemy import (Column, DateTime, ForeignKey, Index, Integer,
                        Numeric, Date, String)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

class TransactionsModel(Base):
    __tablename__ = "transactions"  # esse será o nome da tabela

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer, ForeignKey("users.id"), nullable=False, ondelete="CASCADE"
    )
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    goal_id = Column(Integer, ForeignKey("financial_goals.id"), nullable=True)
    type = Column(String, nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    description = Column(String)
    transaction_date = Column(Date, nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now())

    user = relationship("UsersModel", back_populates="transactions")
    account = relationship("AccountsModel")
    category = relationship("CategoriesModel")
    goal = relationship("FinancialGoalsModel")
    account = relationship("AccountsModel", back_populates="transactions")
    
    __table_args__ = (
        Index("ix_transactions_user_date", "user_id", "transaction_date"),
    )