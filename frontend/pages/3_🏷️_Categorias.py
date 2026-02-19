import streamlit as st
from api import api_get, api_post, api_delete, safe_json

st.set_page_config(page_title="Categorias", page_icon="🏷️", layout="wide")

if not st.session_state.get("token"):
    st.warning("Você precisa estar logado.")
    st.stop()

st.title("🏷️ Categorias")

with st.expander("➕ Criar categoria", expanded=True):
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Nome", placeholder="Ex: Salário, Aluguel, Mercado...")
    with col2:
        cat_type = st.selectbox("Tipo", ["income", "expense"])

    if st.button("Criar categoria"):
        resp = api_post("/categories/", {"name": name, "type": cat_type})
        data = safe_json(resp)

        if resp.status_code in (200, 201):
            st.success("Categoria criada!")
            st.rerun()
        else:
            st.error((data or {}).get("detail") if isinstance(data, dict) else resp.text)

st.divider()

resp = api_get("/categories/")
data = safe_json(resp)

if resp.status_code != 200:
    st.error((data or {}).get("detail") if isinstance(data, dict) else resp.text)
    st.stop()

categories = data or []

st.subheader("📋 Suas categorias")

if not categories:
    st.info("Nenhuma categoria cadastrada ainda.")
    st.stop()

for c in categories:
    with st.container(border=True):
        col1, col2, col3 = st.columns([4, 2, 1])
        col1.write(f"**{c['name']}**")
        col2.write(f"Tipo: {c['type']}")
        if col3.button("🗑️", key=f"del_cat_{c['id']}"):
            r = api_delete(f"/categories/{c['id']}")
            if r.status_code == 204:
                st.success("Categoria removida.")
                st.rerun()
            else:
                d = safe_json(r)
                st.error((d or {}).get("detail") if isinstance(d, dict) else r.text)