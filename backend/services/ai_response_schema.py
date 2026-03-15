from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

# Intenção principal detectada.
AIIntent = Literal[
    "create_transaction",
    "create_category",
    "transfer_between_accounts",
    "unknown",
]

AIRole = Literal["user", "assistant", "system", "tool"]


class AIMessageContext(BaseModel):
    role: AIRole
    content: str


class AIInterpretedTool(BaseModel):
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class AIResponseSchema(BaseModel):
    intent: AIIntent = "unknown"
    reply_to_user: str

    collected_data: dict[str, Any] = Field(default_factory=dict)
    missing_fields: list[str] = Field(default_factory=list)

    awaiting_confirmation: bool = False
    ready_to_execute: bool = False
    should_close_conversation: bool = False

    used_tool: bool = False
    tool_name: str | None = None
    tool_arguments: dict[str, Any] = Field(default_factory=dict)

    confidence: float | None = None
    notes: str | None = None