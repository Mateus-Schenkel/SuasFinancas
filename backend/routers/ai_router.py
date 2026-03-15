from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.dependencies.auth import get_current_user
from backend.services.ai_command_service import (
    execute_ai_command,
    execute_ai_voice_command,
)


router = APIRouter(prefix="/ai", tags=["IA"])


class AITextCommandRequest(BaseModel):
    text: str


@router.post("/text-command")
def process_text_command(
    payload: AITextCommandRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        result = execute_ai_command(
            db=db,
            user_id=current_user.id,
            user_text=payload.text,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno ao processar comando: {str(e)}")


@router.post("/voice-command")
def process_voice_command(
    audio: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        result = execute_ai_voice_command(
            db=db,
            user_id=current_user.id,
            audio_file=audio,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno ao processar áudio: {str(e)}")