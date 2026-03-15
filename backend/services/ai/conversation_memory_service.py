from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from backend.models import AIConversationModel, AIMessageModel


SP_TZ = ZoneInfo("America/Sao_Paulo")


def _now_sp() -> datetime:
    return datetime.now(SP_TZ)


def expire_old_conversations(
    db: Session,
    expiration_minutes: int = 60,
) -> int:
    cutoff = _now_sp() - timedelta(minutes=expiration_minutes)

    conversations = (
        db.query(AIConversationModel)
        .filter(
            AIConversationModel.status == "active",
            AIConversationModel.updated_at < cutoff,
        )
        .all()
    )

    total = 0
    for conversation in conversations:
        conversation.status = "expired"
        conversation.awaiting_confirmation = False
        conversation.updated_at = _now_sp()
        total += 1

    db.commit()
    return total


def get_active_conversation(db: Session, user_id: int) -> AIConversationModel | None:
    return (
        db.query(AIConversationModel)
        .filter(
            AIConversationModel.user_id == user_id,
            AIConversationModel.status == "active",
        )
        .order_by(AIConversationModel.updated_at.desc())
        .first()
    )


def create_conversation(
    db: Session,
    user_id: int,
    current_intent: str | None = None,
    collected_data: dict | None = None,
    missing_fields: list[str] | None = None,
    awaiting_confirmation: bool = False,
    last_user_message: str | None = None,
) -> AIConversationModel:
    conversation = AIConversationModel(
        user_id=user_id,
        status="active",
        current_intent=current_intent,
        collected_data=collected_data or {},
        missing_fields=missing_fields or [],
        awaiting_confirmation=awaiting_confirmation,
        last_user_message=last_user_message,
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def get_or_create_active_conversation(db: Session, user_id: int) -> AIConversationModel:
    conversation = get_active_conversation(db, user_id)
    if conversation:
        return conversation
    return create_conversation(db=db, user_id=user_id)


def append_message(
    db: Session,
    conversation_id: int,
    role: str,
    content: str,
) -> AIMessageModel:
    message = AIMessageModel(
        conversation_id=conversation_id,
        role=role,
        content=content,
    )
    db.add(message)

    conversation = (
        db.query(AIConversationModel)
        .filter(AIConversationModel.id == conversation_id)
        .first()
    )
    if conversation:
        conversation.updated_at = _now_sp()
        if role == "user":
            conversation.last_user_message = content

    db.commit()
    db.refresh(message)
    return message


def get_recent_messages(
    db: Session,
    conversation_id: int,
    limit: int = 10,
) -> list[AIMessageModel]:
    messages = (
        db.query(AIMessageModel)
        .filter(AIMessageModel.conversation_id == conversation_id)
        .order_by(AIMessageModel.created_at.desc())
        .limit(limit)
        .all()
    )
    return list(reversed(messages))


def update_conversation_state(
    db: Session,
    conversation_id: int,
    *,
    current_intent: str | None = None,
    collected_data: dict | None = None,
    missing_fields: list[str] | None = None,
    awaiting_confirmation: bool | None = None,
    status: str | None = None,
    last_user_message: str | None = None,
) -> AIConversationModel | None:
    conversation = (
        db.query(AIConversationModel)
        .filter(AIConversationModel.id == conversation_id)
        .first()
    )
    if not conversation:
        return None

    if current_intent is not None:
        conversation.current_intent = current_intent

    if collected_data is not None:
        conversation.collected_data = collected_data

    if missing_fields is not None:
        conversation.missing_fields = missing_fields

    if awaiting_confirmation is not None:
        conversation.awaiting_confirmation = awaiting_confirmation

    if status is not None:
        conversation.status = status

    if last_user_message is not None:
        conversation.last_user_message = last_user_message

    conversation.updated_at = _now_sp()

    db.commit()
    db.refresh(conversation)
    return conversation


def merge_conversation_collected_data(
    db: Session,
    conversation_id: int,
    new_data: dict,
) -> AIConversationModel | None:
    conversation = (
        db.query(AIConversationModel)
        .filter(AIConversationModel.id == conversation_id)
        .first()
    )
    if not conversation:
        return None

    current_data = conversation.collected_data or {}
    current_data.update(new_data)

    conversation.collected_data = current_data
    conversation.updated_at = _now_sp()

    db.commit()
    db.refresh(conversation)
    return conversation


def mark_conversation_completed(db: Session, conversation_id: int) -> AIConversationModel | None:
    return update_conversation_state(
        db,
        conversation_id,
        status="completed",
        awaiting_confirmation=False,
        missing_fields=[],
    )


def cancel_conversation(db: Session, conversation_id: int) -> AIConversationModel | None:
    return update_conversation_state(
        db,
        conversation_id,
        status="cancelled",
        awaiting_confirmation=False,
    )

def clear_conversation_state(
    db: Session,
    conversation_id: int,
) -> AIConversationModel | None:
    return update_conversation_state(
        db,
        conversation_id,
        current_intent=None,
        collected_data={},
        missing_fields=[],
        awaiting_confirmation=False,
    )


def serialize_message(message: AIMessageModel) -> dict:
    return {
        "id": message.id,
        "conversation_id": message.conversation_id,
        "role": message.role,
        "content": message.content,
        "created_at": message.created_at.isoformat() if message.created_at else None,
    }


def serialize_conversation(conversation: AIConversationModel) -> dict:
    return {
        "id": conversation.id,
        "user_id": conversation.user_id,
        "status": conversation.status,
        "current_intent": conversation.current_intent,
        "collected_data": conversation.collected_data or {},
        "missing_fields": conversation.missing_fields or [],
        "awaiting_confirmation": conversation.awaiting_confirmation,
        "last_user_message": conversation.last_user_message,
        "created_at": conversation.created_at.isoformat() if conversation.created_at else None,
        "updated_at": conversation.updated_at.isoformat() if conversation.updated_at else None,
    }