import re
import requests
import streamlit as st

SPECIAL_CHARS_REGEX = r"[!@#$%^&*(),.?\":{}|<>]"

def extract_error_message(err: Exception) -> str:
    if isinstance(err, ValueError):
        return str(err)
    if isinstance(err, requests.RequestException):
        return "Não foi possível conectar ao servidor. Tente novamente."
    return str(err)

def check_password_strength(pw: str) -> list[str]:
    errors = []
    if len(pw) < 6:
        errors.append("A senha deve ter pelo menos 6 caracteres.")
    if len(pw.encode("utf-8")) > 72:
        errors.append("Senha muito longa (máximo 72 bytes).")
    if not re.search(r"[A-Z]", pw):
        errors.append("A senha deve conter pelo menos 1 letra maiúscula.")
    if not re.search(r"[0-9]", pw):
        errors.append("A senha deve conter pelo menos 1 número.")
    if not re.search(SPECIAL_CHARS_REGEX, pw):
        errors.append("A senha deve conter pelo menos 1 caractere especial.")
    return errors