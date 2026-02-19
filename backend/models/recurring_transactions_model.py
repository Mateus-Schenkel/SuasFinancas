from backend.database import Base
from sqlalchemy import (Column, Date, DateTime, ForeignKey, Integer,
                        Numeric, String, Boolean)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

class RecurringTransactionsModel(Base):
    __tablename__ = "recurring_transactions"  # esse será o nome da tabela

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
    description = Column(String)
    frequency = Column(String, nullable=False)
    start_date = Column(Date)
    end_date = Column(Date)
    is_active = Column(Boolean, default=True)
    last_generated_date = Column(Date)
    created_at = Column(DateTime(timezone=True), default=func.now())

    user = relationship("UsersModel", back_populates="recurring_transactions")
    account = relationship("AccountModel")
    category = relationship("CategoriesModel")
    goal = relationship("FinancialGoalsModel")