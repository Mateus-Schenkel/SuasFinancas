from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas.user_schema import UserCreate, UserLogin, UserResponse
from backend.schemas.auth_schema import ForgotPasswordSchema, ResetPasswordSchema  # ajuste o import conforme seu projeto
from backend.services.user_service import create_user
from backend.services.auth_service import (
    authenticate_user,
    create_access_token,
    generate_email_verification_token,
    verify_email_with_token,
    generate_password_reset_token,
    reset_password_with_token,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=201)
def register(user: UserCreate, db: Session = Depends(get_db)):
    new_user = create_user(db, user)

    # ✅ gera token de verificação no cadastro
    token = generate_email_verification_token(db, new_user)

    # ✅ Em produção: enviar e-mail com link
    # Em DEV: você pode logar/retornar o link
    # link = f"http://localhost:8000/auth/verify-email?token={token}"

    return new_user

@router.get("/verify-email", status_code=200)
def verify_email(token: str, db: Session = Depends(get_db)):
    verify_email_with_token(db, token)
    return {"message": "E-mail confirmado com sucesso."}

@router.post("/login", status_code=200)
def login(user: UserLogin, db: Session = Depends(get_db)):
    authenticated_user = authenticate_user(db, user.email, user.password)
    token = create_access_token(authenticated_user.id)
    return {
        "access_token": token,
        "token_type": "bearer",
        "name": authenticated_user.name,
        "email": authenticated_user.email,
        "id": authenticated_user.id,
    }

@router.post("/forgot-password", status_code=200)
def forgot_password(data: ForgotPasswordSchema, db: Session = Depends(get_db)):
    token = generate_password_reset_token(db, data.email)

    # ✅ Em produção: enviar e-mail com link
    # Em DEV: retornar token para testar (se quiser)
    return {"message": "Se o email existir, um link foi enviado.", "token": token}

@router.post("/reset-password", status_code=200)
def reset_password(data: ResetPasswordSchema, db: Session = Depends(get_db)):
    reset_password_with_token(db, data.token, data.new_password)
    return {"message": "Senha redefinida com sucesso."}