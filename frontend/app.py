import os
import re
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# PASSWORD_RULES_TEXT = """
# **Regras de senha:**
# - mínimo **6 caracteres**
# - pelo menos **1 letra maiúscula (A-Z)**
# - pelo menos **1 número (0-9)**
# - pelo menos **1 caractere especial** (ex: ! @ # $ %)
# """

SPECIAL_CHARS_REGEX = r"[!@#$%^&*(),.?\":{}|<>]"


def _safe_json(resp: requests.Response):
    try:
        return resp.json()
    except Exception:
        return None


def _raise_api_error(resp: requests.Response, data):
    """
    Converte a resposta do FastAPI em uma mensagem amigável.
    Suporta:
      - {"detail": "mensagem"}
      - {"detail": [{"msg": "..."} , ...]}
    """
    if isinstance(data, dict) and "detail" in data:
        detail = data["detail"]

        if isinstance(detail, list) and len(detail) > 0:
            first = detail[0]
            if isinstance(first, dict):
                return ValueError(first.get("msg", "Erro de validação."))
            return ValueError("Erro de validação.")

        if isinstance(detail, str):
            return ValueError(detail)

    return ValueError(resp.text or f"Erro HTTP {resp.status_code}")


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


def login(email: str, password: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/login",
        json={"email": email, "password": password},
        timeout=10,
    )
    data = _safe_json(resp)

    if resp.status_code != 200:
        raise _raise_api_error(resp, data)

    return data


def register(name: str, email: str, password: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/register",
        json={"name": name, "email": email, "password": password},
        timeout=10,
    )
    data = _safe_json(resp)

    if resp.status_code not in (200, 201):
        raise _raise_api_error(resp, data)

    return data

def forgot_password(email: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/forgot-password",
        json={"email": email},
        timeout=10,
    )
    data = _safe_json(resp)
    if resp.status_code != 200:
        raise _raise_api_error(resp, data)
    return data  # pode vir com token em DEV

def reset_password(token: str, new_password: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/reset-password",
        json={"token": token, "new_password": new_password},
        timeout=10,
    )
    data = _safe_json(resp)
    if resp.status_code != 200:
        raise _raise_api_error(resp, data)
    return data

def main():
    st.set_page_config(page_title="SuasFinanças", page_icon="💰", layout="wide")

    if "token" not in st.session_state:
        st.session_state.token = None

    # Sidebar
    with st.sidebar:
        st.title("💰 SuasFinanças")
        if st.session_state.token:
            st.success("Logado")
            if st.button("Sair"):
                st.session_state.token = None
                st.rerun()
        else:
            st.info("Faça login para acessar o menu.")

    # Se não logado, mostra login/register
    if not st.session_state.token:
        st.header("Acesso")
        tab1, tab2, tab3 = st.tabs(["Login", "Criar conta", "Esqueci minha senha"])

        # -------- LOGIN --------
        with tab1:
            with st.form("login_form"):
                email = st.text_input("Email")
                password = st.text_input("Senha", type="password")
                submitted = st.form_submit_button("Entrar")

            if submitted:
                try:
                    data = login(email, password)
                    st.session_state.token = data["access_token"]
                    st.success("Login realizado!")
                    st.rerun()
                except Exception as e:
                    st.error(extract_error_message(e))

        # -------- REGISTER --------
        with tab2:
            #st.markdown(PASSWORD_RULES_TEXT)

            with st.form("register_form"):
                name = st.text_input("Nome")
                email = st.text_input("Email", key="reg_email")
                password = st.text_input("Senha", type="password", key="reg_pass")
                confirm_password = st.text_input(
                    "Confirmar senha", type="password", key="reg_pass2"
                )
                submitted = st.form_submit_button("Criar conta")

            if submitted:
                if password != confirm_password:
                    st.error("As senhas não conferem.")
                else:
                    pw_errors = check_password_strength(password)
                    if pw_errors:
                        # mostra a primeira mensagem (mais direto pro usuário)
                        st.error(pw_errors[0])
                    else:
                        try:
                            register(name, email, password)
                            st.success("Conta criada! Agora faça login.")
                        except Exception as e:
                            st.error(extract_error_message(e))
        with tab3:
            st.subheader("Recuperar senha")

            st.caption("Informe seu e-mail para receber um link/token de redefinição.")

            with st.form("forgot_form"):
                fp_email = st.text_input("Email", key="fp_email")
                send = st.form_submit_button("Enviar")

            if send:
                try:
                    data = forgot_password(fp_email)
                    st.success("Se o email existir, um link foi enviado.")

                    # DEV: se backend estiver retornando token, ajuda a testar
                    if data and data.get("token"):
                        st.info("DEV: token retornado pelo backend (apenas para testes).")
                        st.code(data["token"])

                except Exception as e:
                    st.error(extract_error_message(e))

            st.divider()

            st.subheader("Redefinir senha")

            with st.form("reset_form"):
                token = st.text_input("Token")
                new_password = st.text_input("Nova senha", type="password")
                confirm_new_password = st.text_input("Confirmar nova senha", type="password")
                reset_btn = st.form_submit_button("Redefinir senha")

            if reset_btn:
                if new_password != confirm_new_password:
                    st.error("As senhas não conferem.")
                else:
                    pw_errors = check_password_strength(new_password)
                    if pw_errors:
                        st.error(pw_errors[0])
                    else:
                        try:
                            reset_password(token, new_password)
                            st.success("Senha redefinida! Agora faça login.")
                        except Exception as e:
                            st.error(extract_error_message(e))

        st.stop()

    # Logado: home simples (pages aparecem no menu automaticamente)
    st.header("Bem-vindo 👋")
    st.write("Use o menu à esquerda para acessar Contas, Categorias e Lançamentos.")


if __name__ == "__main__":
    main()