import json
from typing import Any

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
        "arguments": {...}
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
                "arguments": arguments,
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


def interpret_user_command(user_text: str) -> dict:
    """
    Interpreta o comando do usuário usando GPT e tools.

    Retorna um dict no formato:
    {
        "used_tool": True/False,
        "tool_name": str | None,
        "tool_arguments": dict | None,
        "message": str
    }
    """
    if not user_text or not user_text.strip():
        raise ValueError("O comando do usuário está vazio.")

    client = get_openai_client()
    model = get_default_chat_model()
    system_prompt = build_system_prompt()
    tools = get_finance_tools()

    response = client.responses.create(
        model=model,
        input=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_text.strip(),
            },
        ],
        tools=tools,
    )

    tool_call = extract_tool_call(response)

    if tool_call:
        return {
            "used_tool": True,
            "tool_name": tool_call["name"],
            "tool_arguments": tool_call["arguments"],
            "message": f"Tool selecionada: {tool_call['name']}",
            "raw_response": response,
        }

    text_message = extract_text_response(response)

    return {
        "used_tool": False,
        "tool_name": None,
        "tool_arguments": None,
        "message": text_message or "Não foi possível interpretar o comando.",
        "raw_response": response,
    }