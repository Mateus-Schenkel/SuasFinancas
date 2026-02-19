import os
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


def login(email: str, password: str):
    url = f"{API_BASE_URL}/auth/login"
    resp = requests.post(
        url,
        json={"email": email, "password": password},
        timeout=10,
    )

    try:
        data = resp.json()
    except Exception:
        data = None

    if resp.status_code != 200:
        detail = (data or {}).get("detail") if isinstance(data, dict) else None
        raise ValueError(detail or resp.text or f"Erro HTTP {resp.status_code}")

    return data

def register(name: str, email: str, password: str):
    url = f"{API_BASE_URL}/auth/register"
    resp = requests.post(
        url,
        json={"name": name, "email": email, "password": password},
        timeout=10,
    )

    # tenta ler JSON, mas não quebra se não for JSON
    try:
        data = resp.json()
    except Exception:
        data = None

    if resp.status_code not in (200, 201):
        detail = (data or {}).get("detail") if isinstance(data, dict) else None
        raise ValueError(detail or resp.text or f"Erro HTTP {resp.status_code}")

    return data


def main():
    st.set_page_config(page_title="SuasFinanças", page_icon="💰")

    if "token" not in st.session_state:
        st.session_state.token = None

    if st.session_state.token:
        st.success("Você está logado!")
        if st.button("Sair"):
            st.session_state.token = None
            st.rerun()
        return

    st.title("💰 SuasFinanças")

    tab1, tab2 = st.tabs(["Login", "Criar Conta"])

    # LOGIN
    with tab1:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Senha", type="password")
            submitted = st.form_submit_button("Entrar")

            if submitted:
                try:
                    data = login(email, password)
                    st.session_state.token = data["access_token"]
                    st.success("Login realizado com sucesso!")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))

    # REGISTER
    with tab2:
        with st.form("register_form"):
            name = st.text_input("Nome")
            email = st.text_input("Email", key="register_email")
            password = st.text_input("Senha", type="password", key="register_password")
            submitted = st.form_submit_button("Criar Conta")

            if submitted:
                try:
                    register(name, email, password)
                    st.success("Conta criada! Agora faça login.")
                except ValueError as e:
                    st.error(str(e))


if __name__ == "__main__":
    main()