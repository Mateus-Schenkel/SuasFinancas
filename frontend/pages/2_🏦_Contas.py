import streamlit as st
from decimal import Decimal

from api import api_get, api_post, api_delete, safe_json

st.set_page_config(page_title="Contas", page_icon="🏦", layout="wide")

if not st.session_state.get("token"):
    st.warning("Você precisa estar logado.")
    st.stop()

st.title("🏦 Contas")

# Criar conta
with st.expander("➕ Criar nova conta", expanded=True):
    col1, col2, col3 = st.columns(3)

    with col1:
        name = st.text_input("Nome da conta", placeholder="Ex: Nubank, Inter, Caixa...")
    with col2:
        acc_type = st.selectbox(
            "Tipo",
            ["Conta Corrente", "Poupança", "Cartão de Crédito", "Investimento", "Dinheiro físico"],
        )
    with col3:
        initial_balance = st.number_input("Saldo inicial", min_value=0.0, step=10.0)

    if st.button("Criar conta"):
        payload = {"name": name, "type": acc_type, "initial_balance": str(Decimal(str(initial_balance)))}
        resp = api_post("/accounts/", payload)
        data = safe_json(resp)

        if resp.status_code in (200, 201):
            st.success("Conta criada!")
            st.rerun()
        else:
            st.error((data or {}).get("detail") if isinstance(data, dict) else resp.text)

st.divider()

# Listar contas
resp = api_get("/accounts/")
data = safe_json(resp)

if resp.status_code != 200:
    st.error((data or {}).get("detail") if isinstance(data, dict) else resp.text)
    st.stop()

accounts = data or []

st.subheader("📋 Suas contas")

if not accounts:
    st.info("Nenhuma conta cadastrada ainda.")
    st.stop()

for acc in accounts:
    with st.container(border=True):
        col1, col2, col3, col4 = st.columns([3, 2, 2, 1])

        col1.write(f"**{acc['name']}**")
        col2.write(f"Tipo: {acc['type']}")
        col3.write(f"Saldo atual: **R$ {acc.get('current_balance', 0)}**")

        if col4.button("🗑️", key=f"del_{acc['id']}"):
            r = api_delete(f"/accounts/{acc['id']}")
            if r.status_code == 204:
                st.success("Conta removida.")
                st.rerun()
            else:
                d = safe_json(r)
                st.error((d or {}).get("detail") if isinstance(d, dict) else r.text)