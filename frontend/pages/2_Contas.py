import streamlit as st
from decimal import Decimal

from api import api_get, api_post, api_delete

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
            placeholder=""
        )
    with col3:
        initial_balance = st.number_input("Saldo inicial", min_value=0.0, step=10.0)

    if st.button("Criar conta"):
        try:
            payload = {
                "name": name,
                "type": acc_type,
                "initial_balance": str(Decimal(str(initial_balance))),
            }
            api_post("/accounts/", payload)
            st.success("Conta criada!")
            st.rerun()
        except Exception as e:
            st.error(str(e))

st.divider()

# Listar contas
try:
    accounts = api_get("/accounts/") or []
except Exception as e:
    st.error(str(e))
    st.stop()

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
            try:
                api_delete(f"/accounts/{acc['id']}")
                st.success("Conta removida.")
                st.rerun()
            except Exception as e:
                st.error(str(e))