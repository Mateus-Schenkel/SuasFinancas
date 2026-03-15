from fastapi import UploadFile
from backend.services.ai.openai_client import (
    get_openai_client,
    get_default_transcription_model,
)


def transcribe_audio_file(audio_file: UploadFile) -> str:
    if not audio_file:
        raise ValueError("Nenhum arquivo de áudio foi enviado.")

    client = get_openai_client()
    model = get_default_transcription_model()

    audio_file.file.seek(0)

    transcript = client.audio.transcriptions.create(
        model=model,
        file=(audio_file.filename or "audio.wav", audio_file.file, audio_file.content_type or "audio/wav"),
    )

    text = getattr(transcript, "text", None)

    if not text or not text.strip():
        raise ValueError("Não foi possível transcrever o áudio.")

    return text.strip()