from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
import secrets
import os

from backend.models import UsersModel
from backend.services.email_service import send_email

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ✅ Em produção, pegue do .env (NUNCA hardcode)
SECRET_KEY = os.getenv("SECRET_KEY", "SUPER_SECRET_KEY_CHANGE_ME")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
PUBLIC_BACKEND_URL = os.getenv("PUBLIC_BACKEND_URL", "http://localhost:8000")

# ✅ Expirações
RESET_TOKEN_EXPIRE_MINUTES = 15
EMAIL_VERIFY_EXPIRE_MINUTES = 60 * 24  # 24h

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def authenticate_user(db: Session, email: str, password: str):
    user = db.query(UsersModel).filter(UsersModel.email == email).first()

    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # ✅ Bloqueio até confirmar e-mail (recomendado)
    if not user.is_email_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Confirme seu e-mail antes de entrar.",
        )

    return user

def create_access_token(user_id: int):
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

# ----------------------------
# ✅ Email verification
# ----------------------------
def generate_email_verification_token(db: Session, user: UsersModel) -> str:
    token = secrets.token_urlsafe(32)
    user.email_verification_token = token
    user.email_verification_expires = datetime.now(timezone.utc) + timedelta(minutes=EMAIL_VERIFY_EXPIRE_MINUTES)
    user.is_email_verified = False
    db.commit()
    db.refresh(user)
    link = f"{PUBLIC_BACKEND_URL}/auth/verify-email?token={token}"

    send_email(
    to_email=user.email,
    subject="Confirme seu e-mail - SuasFinanças",
    body=f"Olá, {user.name}!\n\nConfirme seu e-mail clicando no link abaixo:\n{link}\n\nSe você não criou esta conta, ignore este email."
    )

    return token

def verify_email_with_token(db: Session, token: str):
    user = db.query(UsersModel).filter(UsersModel.email_verification_token == token).first()

    if not user:
        raise HTTPException(status_code=400, detail="Token inválido.")

    if not user.email_verification_expires or user.email_verification_expires < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Token expirado.")

    user.is_email_verified = True
    user.email_verification_token = None
    user.email_verification_expires = None
    db.commit()
    return user

# ----------------------------
# ✅ Password reset
# ----------------------------
def generate_password_reset_token(db: Session, email: str):
    user = db.query(UsersModel).filter(UsersModel.email == email).first()

    # ✅ Segurança: não revelar se o e-mail existe
    if not user:
        return None

    token = secrets.token_urlsafe(32)
    user.reset_token = token
    user.reset_token_expires = datetime.now(timezone.utc) + timedelta(minutes=RESET_TOKEN_EXPIRE_MINUTES)
    db.commit()

    link = f"{PUBLIC_BACKEND_URL}/reset?token={token}"  # pode ser uma página do Streamlit futuramente
    # ou, se preferir direto no backend:
    # link = f"{PUBLIC_BACKEND_URL}/auth/reset-password?token={token}" (mas seu reset é POST)

    send_email(
        to_email=user.email,
        subject="Redefinição de senha - SuasFinanças",
        body=f"Você solicitou redefinição de senha.\n\nUse o token abaixo (ou link) para redefinir:\n\nTOKEN:\n{token}\n\nLINK:\n{link}\n\nSe não foi você, ignore."
    )
    
    return token


def reset_password_with_token(db: Session, token: str, new_password: str):
    user = db.query(UsersModel).filter(UsersModel.reset_token == token).first()

    if not user:
        raise HTTPException(status_code=400, detail="Token inválido.")

    if not user.reset_token_expires or user.reset_token_expires < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Token expirado.")

    user.password_hash = hash_password(new_password)
    user.reset_token = None
    user.reset_token_expires = None
    db.commit()
    return user