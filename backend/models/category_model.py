from backend.database import Base
from sqlalchemy import (Column, DateTime, ForeignKey, Index, Integer,
                        String, UniqueConstraint)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

class CategoriesModel(Base):
    __tablename__ = "categories"  # esse será o nome da tabela

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False,
    )
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now())

    user = relationship("UsersModel", back_populates="categories")
    
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_user_category"),
        Index("ix_categories_user_id", "user_id"),
    )