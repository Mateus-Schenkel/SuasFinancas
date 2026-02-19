import streamlit as st
from datetime import date
from decimal import Decimal

from api import api_get, api_post, api_delete, safe_json

st.set_page_config(page_title="Lançamentos", page_icon="🧾", layout="wide")

if not st.session_state.get("token"):
    st.warning("Você precisa estar logado.")
    st.stop()

st.title("🧾 Lançamentos")

# carregar contas e categorias para selects
acc_resp = api_get("/accounts/")
cat_resp = api_get("/categories/")

accounts = safe_json(acc_resp) or []
categories = safe_json(cat_resp) or []

if acc_resp.status_code != 200:
    st.error("Erro ao carregar contas.")
    st.stop()

if cat_resp.status_code != 200:
    st.error("Erro ao carregar categorias.")
    st.stop()

if not accounts:
    st.info("Cadastre uma conta antes de lançar transações.")
    st.stop()

if not categories:
    st.info("Cadastre uma categoria antes de lançar transações.")
    st.stop()

acc_options = {f"{a['name']} (id={a['id']})": a["id"] for a in accounts}
cat_options = {f"{c['name']} [{c['type']}] (id={c['id']})": c["id"] for c in categories}

with st.expander("➕ Novo lançamento", expanded=True):
    col1, col2, col3 = st.columns(3)

    with col1:
        account_label = st.selectbox("Conta", list(acc_options.keys()))
    with col2:
        category_label = st.selectbox("Categoria", list(cat_options.keys()))
    with col3:
        tx_type = st.selectbox("Tipo", ["income", "expense"])

    col4, col5 = st.columns(2)
    with col4:
        amount = st.number_input("Valor", min_value=0.01, step=10.0)
    with col5:
        tx_date = st.date_input("Data", value=date.today())

    description = st.text_input("Descrição", placeholder="Opcional")

    if st.button("Lançar"):
        payload = {
            "account_id": acc_options[account_label],
            "category_id": cat_options[category_label],
            "type": tx_type,
            "amount": str(Decimal(str(amount))),
            "transaction_date": tx_date.isoformat(),
            "description": description or None,
        }

        resp = api_post("/transactions/", payload)
        data = safe_json(resp)

        if resp.status_code in (200, 201):
            st.success("Lançamento criado!")
            st.rerun()
        else:
            st.error((data or {}).get("detail") if isinstance(data, dict) else resp.text)

st.divider()

# listar transações
resp = api_get("/transactions/")
data = safe_json(resp)

if resp.status_code != 200:
    st.error((data or {}).get("detail") if isinstance(data, dict) else resp.text)
    st.stop()

transactions = data or []

st.subheader("📋 Últimos lançamentos")

if not transactions:
    st.info("Nenhum lançamento ainda.")
    st.stop()

for t in transactions[:50]:
    with st.container(border=True):
        col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 2, 1])

        col1.write(f"**{t['transaction_date']}**")
        col2.write(t["account_name"])
        col3.write(t["category_name"])
        col4.write(f"{t['type']} • R$ {t['amount']}")

        if col5.button("🗑️", key=f"del_tx_{t['id']}"):
            r = api_delete(f"/transactions/{t['id']}")
            if r.status_code == 204:
                st.success("Removido.")
                st.rerun()
            else:
                d = safe_json(r)
                st.error((d or {}).get("detail") if isinstance(d, dict) else r.text)