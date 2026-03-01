import streamlit as st
from datetime import date
from decimal import Decimal

from api import api_get, api_post, api_delete

st.set_page_config(page_title="Lançamentos", page_icon="🧾", layout="wide")

TYPE_LABEL = {"income": "Entrada", "expense": "Saída"}

if not st.session_state.get("token"):
    st.warning("Você precisa estar logado.")
    st.stop()

st.title("🧾 Lançamentos")

# carregar contas e categorias para selects
try:
    accounts = api_get("/accounts/") or []
except Exception as e:
    st.error(f"Erro ao carregar contas: {e}")
    st.stop()

try:
    categories = api_get("/categories/") or []
except Exception as e:
    st.error(f"Erro ao carregar categorias: {e}")
    st.stop()

if not accounts:
    st.info("Cadastre uma conta antes de lançar transações.")
    st.stop()

if not categories:
    st.info("Cadastre uma categoria antes de lançar transações.")
    st.stop()

# Conta: label -> id (mostra só nome)
acc_options = {}
for a in accounts:
    label = a.get("name", "")
    if label in acc_options:
        label = f"{label} ({a['id']})"
    acc_options[label] = a["id"]

# Categoria: label -> id (mostra só nome)
cat_options = {}
for c in categories:
    label = c.get("name", "")
    if label in cat_options:
        label = f"{label} ({c['id']})"
    cat_options[label] = c["id"]

# Map id -> categoria (para descobrir tipo)
cat_by_id = {c["id"]: c for c in categories}

with st.expander("➕ Novo lançamento", expanded=True):
    col1, col2, col3 = st.columns(3)

    with col1:
        account_label = st.selectbox("Conta", list(acc_options.keys()))

    with col2:
        category_label = st.selectbox("Categoria", list(cat_options.keys()))

    # tipo automático baseado na categoria selecionada
    selected_cat_id = cat_options[category_label]
    selected_cat = cat_by_id.get(selected_cat_id)
    selected_type = (selected_cat or {}).get("type", "income")
    selected_type_label = TYPE_LABEL.get(selected_type, selected_type)

    with col3:
        st.text_input("Tipo (automático)", value=selected_type_label, disabled=True)

    col4, col5 = st.columns(2)
    with col4:
        amount = st.number_input("Valor", min_value=0.00, step=10.0)
    with col5:
        tx_date = st.date_input("Data", value=date.today())

    description = st.text_input("Descrição", placeholder="Opcional")

    if st.button("Lançar"):
        try:
            payload = {
                "account_id": acc_options[account_label],
                "category_id": selected_cat_id,
                "amount": str(Decimal(str(amount))),
                "transaction_date": tx_date.isoformat(),
                "description": description or None,
            }
            api_post("/transactions/", payload)
            st.success("Lançamento criado!")
            st.rerun()
        except Exception as e:
            st.error(str(e))

st.divider()

# listar transações
try:
    transactions = api_get("/transactions/") or []
except Exception as e:
    st.error(str(e))
    st.stop()
    
st.subheader("📋 Últimos lançamentos")

if not transactions:
    st.info("Nenhum lançamento ainda.")
    st.stop()

# Cabeçalho
h1, h2, h3, h4, h5, h6, h7 = st.columns([2, 2, 2, 1.2, 1.2, 1.3, 0.7])
h1.markdown("**Data**")
h2.markdown("**Conta**")
h3.markdown("**Categoria**")
h4.markdown("**Entrada**")
h5.markdown("**Saída**")
h6.markdown("**Saldo**")
h7.markdown("**Ações**")

st.divider()

for t in transactions[:50]:
    with st.container(border=True):
        c1, c2, c3, c4, c5, c6, c7 = st.columns([2, 2, 2, 1.2, 1.2, 1.3, 0.7])

        c1.write(str(t["transaction_date"]))
        c2.write(t.get("account_name", f"Conta #{t.get('account_id')}"))
        c3.write(t.get("category_name", f"Categoria #{t.get('category_id')}"))

        # separa entrada/saída (amount costuma vir positivo)
        if t.get("type") == "income":
            c4.write(f"R$ {t['amount']}")
            c5.write("—")
        else:
            c4.write("—")
            c5.write(f"R$ {t['amount']}")

        # NOVO: saldo consolidado após a transação (vem do backend)
        rb = t.get("running_balance")
        c6.write(f"R$ {rb}" if rb is not None else "—")

        if c7.button("🗑️", key=f"del_tx_{t['id']}"):
            try:
                api_delete(f"/transactions/{t['id']}")
                st.success("Removido.")
                st.rerun()
            except Exception as e:
                st.error(str(e))