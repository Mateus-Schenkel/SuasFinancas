import os
from openai import OpenAI


def get_openai_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY não encontrada. "
            "Defina a variável no arquivo .env do backend."
        )

    return OpenAI(api_key=api_key)


def get_default_chat_model() -> str:
    return os.getenv("OPENAI_MODEL", "gpt-5.4")


def get_default_transcription_model() -> str:
    return os.getenv("OPENAI_TRANSCRIBE_MODEL", "gpt-4o-mini-transcribe")