import streamlit as st
from api import api_get, api_post, api_delete

st.set_page_config(page_title="Categorias", page_icon="🏷️", layout="wide")

TYPE_LABEL = {"income": "Entrada", "expense": "Saída"}
LABEL_TYPE = {"Entrada": "income", "Saída": "expense"}

if not st.session_state.get("token"):
    st.warning("Você precisa estar logado.")
    st.stop()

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
        
st.title("Categorias")

with st.expander("+ Criar categoria", expanded=True):
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Nome", placeholder="Ex: Salário, Aluguel, Mercado...")
    with col2:
        tipo_label = st.selectbox("Tipo", ["Entrada", "Saída"])

    if st.button("Criar categoria"):
        try:
            cat_type = LABEL_TYPE[tipo_label]  # envia income/expense
            api_post("/categories/", {"name": name, "type": cat_type})
            st.success("Categoria criada!")
            st.rerun()
        except Exception as e:
            st.error(str(e))

st.divider()

try:
    categories = api_get("/categories/") or []
except Exception as e:
    st.error(str(e))
    st.stop()

st.subheader("Suas categorias")

if not categories:
    st.info("Nenhuma categoria cadastrada ainda.")
    st.stop()

for c in categories:
    with st.container(border=True):
        col1, col2, col3 = st.columns([4, 2, 1])
        col1.write(f"**{c['name']}**")
        col2.write(f"Tipo: {TYPE_LABEL.get(c.get('type'), c.get('type'))}")

        if col3.button("🗑️", key=f"del_cat_{c['id']}"):
            try:
                api_delete(f"/categories/{c['id']}")
                st.success("Categoria removida.")
                st.rerun()
            except Exception as e:
                st.error(str(e))