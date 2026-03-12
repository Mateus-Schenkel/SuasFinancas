import streamlit as st
from api import get_me, update_me, delete_me
from ui_utils import extract_error_message, check_password_strength  # recomendo criar, mas se não quiser, pode colar as funções aqui

st.set_page_config(page_title="Configurações", page_icon="⚙️", layout="wide")

# Bloqueia acesso sem login
if not st.session_state.get("token"):
    st.switch_page("1_Dashboard.py")

def go_to_login(message: str | None = None):
    st.session_state.token = None
    st.session_state.view = "login"
    st.cache_data.clear()
    if message:
        st.session_state.flash = message
    st.switch_page("1_Dashboard.py")

with st.sidebar:
    st.title("💰 SuasFinanças")
    st.success("Logado")
    if st.button("Sair"):
        go_to_login("Você saiu da sua conta.")

st.title("Configurações")

tab_minha_conta, tab_seguranca, tab_outros = st.tabs(["👤 Minha conta", "🔒 Segurança", "⚙️ Outros"])

# Carrega usuário atual
try:
    me = get_me()
except Exception as e:
    st.error(extract_error_message(e))
    st.stop()

with tab_minha_conta:
    st.subheader("Dados do perfil")

    name = st.text_input("Nome", value=me.get("name", ""))
    email = st.text_input("Email", value=me.get("email", ""))

    if st.button("Salvar alterações", type="primary"):
        try:
            updated = update_me({"name": name, "email": email})
            st.success("Dados atualizados com sucesso.")
            # opcional: atualizar 'me' localmente
            me = updated
        except Exception as e:
            st.error(extract_error_message(e))

    st.divider()
    st.subheader("⚠️ Zona de risco")

    confirm = st.checkbox("Eu entendo que esta ação é permanente.")
    confirm_text = st.text_input('Digite "DELETAR" para confirmar', placeholder="DELETAR")
    can_delete = confirm and confirm_text.strip().upper() == "DELETAR"

    if st.button("🗑️ Deletar minha conta", type="primary", disabled=not can_delete):
        try:
            delete_me()
            go_to_login("Sua conta foi deletada.")
        except Exception as e:
            st.error(extract_error_message(e))

with tab_seguranca:
    st.subheader("Trocar senha")

    new_password = st.text_input("Nova senha", type="password")
    confirm_new_password = st.text_input("Confirmar nova senha", type="password")

    if st.button("Atualizar senha"):
        if new_password != confirm_new_password:
            st.error("As senhas não conferem.")
        else:
            pw_errors = check_password_strength(new_password)
            if pw_errors:
                st.error(pw_errors[0])
            else:
                try:
                    update_me({"password": new_password})
                    st.success("Senha atualizada com sucesso.")
                except Exception as e:
                    st.error(extract_error_message(e))

with tab_outros:
    st.write("Outras configurações aqui…")