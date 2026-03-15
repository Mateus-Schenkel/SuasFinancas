from __future__ import annotations

import json
from typing import Any

from backend.schemas.ai_response_schema import AIResponseSchema
from backend.services.ai.openai_client import (
    get_openai_client,
    get_default_chat_model,
)
from backend.services.ai.prompt_builder import build_system_prompt
from backend.services.ai.tool_registry import get_finance_tools


def extract_tool_call(response: Any) -> dict | None:
    """
    Extrai a primeira tool call encontrada na resposta da OpenAI.
    Retorna um dict no formato:
    {
        "name": "create_transaction",
        "arguments": {...},
        "call_id": "..."
    }
    """
    output = getattr(response, "output", None) or []

    for item in output:
        item_type = getattr(item, "type", None)

        if item_type == "function_call":
            raw_arguments = getattr(item, "arguments", "{}")
            try:
                arguments = json.loads(raw_arguments) if isinstance(raw_arguments, str) else raw_arguments
            except json.JSONDecodeError:
                arguments = {}

            return {
                "name": getattr(item, "name", None),
                "arguments": arguments or {},
                "call_id": getattr(item, "call_id", None),
            }

    return None


def extract_text_response(response: Any) -> str:
    """
    Extrai texto simples da resposta do modelo quando ele não chama tool.
    """
    output = getattr(response, "output", None) or []
    texts: list[str] = []

    for item in output:
        if getattr(item, "type", None) == "message":
            content = getattr(item, "content", None) or []
            for part in content:
                if getattr(part, "type", None) in ("output_text", "text"):
                    text_value = getattr(part, "text", "")
                    if text_value:
                        texts.append(text_value)

    return "\n".join(texts).strip()


def _safe_dict(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def _safe_list(value: Any) -> list:
    return value if isinstance(value, list) else []


def _format_recent_messages(recent_messages: list[dict] | None) -> str:
    if not recent_messages:
        return "Sem histórico recente."

    lines: list[str] = []
    for msg in recent_messages:
        role = (msg.get("role") or "unknown").strip()
        content = (msg.get("content") or "").strip()
        if content:
            lines.append(f"{role}: {content}")

    return "\n".join(lines) if lines else "Sem histórico recente."


def _format_conversation_state(conversation_state: dict | None) -> str:
    if not conversation_state:
        return "Sem estado de conversa anterior."

    current_intent = conversation_state.get("current_intent")
    collected_data = _safe_dict(conversation_state.get("collected_data"))
    missing_fields = _safe_list(conversation_state.get("missing_fields"))
    awaiting_confirmation = bool(conversation_state.get("awaiting_confirmation", False))
    status = conversation_state.get("status")

    return (
        "Estado atual da conversa:\n"
        f"- status: {status}\n"
        f"- intenção atual: {current_intent}\n"
        f"- dados já coletados: {json.dumps(collected_data, ensure_ascii=False)}\n"
        f"- campos faltantes: {json.dumps(missing_fields, ensure_ascii=False)}\n"
        f"- aguardando confirmação: {awaiting_confirmation}"
    )


def _build_contextual_user_input(
    user_text: str,
    conversation_state: dict | None = None,
    recent_messages: list[dict] | None = None,
) -> str:
    context_block = _format_conversation_state(conversation_state)
    history_block = _format_recent_messages(recent_messages)

    return f"""
Mensagem atual do usuário:
{user_text.strip()}

{context_block}

Histórico recente:
{history_block}

Instruções:
- Use a mensagem atual como prioridade principal.
- Aproveite o estado anterior apenas para continuar a conversa quando fizer sentido.
- Se faltarem dados essenciais, não invente.
- Só selecione uma tool quando houver dados suficientes para execução.
- Se ainda não for possível executar, responda de forma curta e objetiva ao usuário.
""".strip()


def _tool_call_to_ai_response(tool_call: dict) -> dict:
    tool_name = tool_call.get("name")
    tool_arguments = _safe_dict(tool_call.get("arguments"))

    response = AIResponseSchema(
        intent=tool_name if tool_name in {
            "create_transaction",
            "create_category",
            "transfer_between_accounts",
        } else "unknown",
        reply_to_user=f"Tool selecionada: {tool_name}",
        collected_data=tool_arguments,
        missing_fields=[],
        awaiting_confirmation=False,
        ready_to_execute=True,
        should_close_conversation=False,
        used_tool=True,
        tool_name=tool_name,
        tool_arguments=tool_arguments,
    )

    return response.model_dump()


def _text_to_ai_response(text_message: str) -> dict:
    response = AIResponseSchema(
        intent="unknown",
        reply_to_user=text_message or "Não foi possível interpretar o comando.",
        collected_data={},
        missing_fields=[],
        awaiting_confirmation=False,
        ready_to_execute=False,
        should_close_conversation=False,
        used_tool=False,
        tool_name=None,
        tool_arguments={},
    )
    return response.model_dump()


def interpret_user_command(
    user_text: str,
    conversation_state: dict | None = None,
    recent_messages: list[dict] | None = None,
) -> dict:
    """
    Interpreta o comando do usuário usando GPT e tools.

    Retorna um dict compatível com AIResponseSchema.
    """
    if not user_text or not user_text.strip():
        raise ValueError("O comando do usuário está vazio.")

    client = get_openai_client()
    model = get_default_chat_model()
    system_prompt = build_system_prompt()
    tools = get_finance_tools()

    contextual_user_input = _build_contextual_user_input(
        user_text=user_text,
        conversation_state=conversation_state,
        recent_messages=recent_messages,
    )

    response = client.responses.create(
        model=model,
        input=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": contextual_user_input,
            },
        ],
        tools=tools,
    )

    tool_call = extract_tool_call(response)

    if tool_call:
        result = _tool_call_to_ai_response(tool_call)
        result["raw_response"] = response
        return result

    text_message = extract_text_response(response)
    result = _text_to_ai_response(text_message)
    result["raw_response"] = response
    return result