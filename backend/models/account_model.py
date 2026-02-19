from backend.database import Base
from sqlalchemy import (Column, DateTime, ForeignKey, Index, Integer,
                        Numeric, String)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

class AccountModel(Base):
    __tablename__ = "accounts"  # esse será o nome da tabela

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False,
    )
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)
    initial_balance = Column(Numeric(12, 2), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now())
    user = relationship("UsersModel", back_populates="accounts")
    transactions = relationship("TransactionsModel", back_populates="account")
    
    __table_args__ = (Index("ix_accounts_user_id", "user_id"),)