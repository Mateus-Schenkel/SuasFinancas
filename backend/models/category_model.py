from database import Base
from sqlalchemy import (Column, DateTime, ForeignKey, Index, Integer,
                        String, UniqueConstraint)
from sqlalchemy.sql import func

class CategoriesModel(Base):
    __tablename__ = "categories"  # esse será o nome da tabela

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer, ForeignKey("users.id"), nullable=False, ondelete="CASCADE"
    )
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_user_category"),
        Index("ix_categories_user_id", "user_id"),
    )