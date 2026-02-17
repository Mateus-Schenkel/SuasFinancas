from database import Base
from sqlalchemy import (Column, Date, DateTime, ForeignKey, Integer,
                        Numeric, String)
from sqlalchemy.sql import func

class FinancialGoalsModel(Base):
    __tablename__ = "financial_goals"  # esse será o nome da tabela

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer, ForeignKey("users.id"), nullable=False, ondelete="CASCADE"
    )
    name = Column(String, nullable=False)
    target_amount = Column(Numeric(12, 2), nullable=False)
    deadline = Column(Date)
    created_at = Column(DateTime(timezone=True), default=func.now())
