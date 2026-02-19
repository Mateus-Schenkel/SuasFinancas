import os
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


def _safe_json(resp):
    try:
        return resp.json()
    except Exception:
        return None


def login(email: str, password: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/login",
        json={"email": email, "password": password},
        timeout=10,
    )
    data = _safe_json(resp)

    if resp.status_code != 200:
        detail = (data or {}).get("detail") if isinstance(data, dict) else None
        raise ValueError(detail or resp.text or f"Erro HTTP {resp.status_code}")

    return data


def register(name: str, email: str, password: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/register",
        json={"name": name, "email": email, "password": password},
        timeout=10,
    )
    data = _safe_json(resp)

    if resp.status_code not in (200, 201):
        detail = (data or {}).get("detail") if isinstance(data, dict) else None
        raise ValueError(detail or resp.text or f"Erro HTTP {resp.status_code}")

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

        tab1, tab2 = st.tabs(["Login", "Criar conta"])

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
                    st.error(str(e))

        with tab2:
            with st.form("register_form"):
                name = st.text_input("Nome")
                email = st.text_input("Email", key="reg_email")
                password = st.text_input("Senha", type="password", key="reg_pass")
                submitted = st.form_submit_button("Criar conta")

            if submitted:
                try:
                    register(name, email, password)
                    st.success("Conta criada! Agora faça login.")
                except Exception as e:
                    st.error(str(e))

        st.stop()

    # logado: só mostra uma home simples (as pages aparecem no menu automaticamente)
    st.header("Bem-vindo 👋")
    st.write("Use o menu à esquerda para acessar Contas, Categorias e Lançamentos.")


if __name__ == "__main__":
    main()