from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from backend.models import Base


def _now_sp():
    return datetime.now(ZoneInfo("America/Sao_Paulo"))


class AIConversationModel(Base):
    __tablename__ = "ai_conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    status = Column(String, nullable=False, default="active", index=True)
    current_intent = Column(String, nullable=True, index=True)

    collected_data = Column(JSONB, nullable=False, default=dict)
    missing_fields = Column(JSONB, nullable=False, default=list)

    awaiting_confirmation = Column(Boolean, nullable=False, default=False)
    last_user_message = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=_now_sp)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_now_sp, onupdate=_now_sp)

    messages = relationship(
        "AIMessageModel",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="AIMessageModel.created_at.asc()",
    )