from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from backend.models import Base


def _now_sp():
    return datetime.now(ZoneInfo("America/Sao_Paulo"))


class AIMessageModel(Base):
    __tablename__ = "ai_messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(
        Integer,
        ForeignKey("ai_conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    role = Column(String, nullable=False, index=True)  # user | assistant | system | tool
    content = Column(Text, nullable=False)

    created_at = Column(DateTime(timezone=True), nullable=False, default=_now_sp)

    conversation = relationship(
        "AIConversationModel",
        back_populates="messages",
    )