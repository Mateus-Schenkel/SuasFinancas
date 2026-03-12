import streamlit as st
from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from api import api_get, api_post, api_delete, api_put

today_br = datetime.now(ZoneInfo("America/Sao_Paulo")).date() #ajuste data atual correta

# formatar em valores em reais
def format_brl(value):
    if value is None:
        return "—"
    try:
        value = float(value)
        s = f"{value:,.2f}"
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")
        return f"R$ {s}"
    except Exception:
        return "—"
    
st.set_page_config(page_title="Lançamentos", page_icon="🧾", layout="wide")

TYPE_LABEL = {"income": "Entrada", "expense": "Saída"}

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

st.title("Lançamentos")

if "edit_tx" not in st.session_state:
    st.session_state.edit_tx = None
    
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

with st.expander("+ Novo lançamento", expanded=True):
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
        tx_date = st.date_input("Data", value=today_br, format="DD/MM/YYYY")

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
    
st.subheader("Últimos lançamentos")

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

        data_formatada = datetime.strptime(str(t["transaction_date"]), "%Y-%m-%d").strftime("%d/%m/%Y")
        c1.write(data_formatada)
        c2.write(t.get("account_name", f"Conta #{t.get('account_id')}"))
        c3.write(t.get("category_name", f"Categoria #{t.get('category_id')}"))

        # separa entrada/saída (amount costuma vir positivo)
        if t.get("type") == "income":
            c4.write(format_brl(t.get("amount")))
            c5.write("—")
        else:
            c4.write("—")
            c5.write(format_brl(t.get("amount")))

        # saldo consolidado após a transação
        rb = t.get("running_balance")
        c6.write(format_brl(rb))

        # Ações: editar + deletar
        a1, a2 = c7.columns(2)

        if a1.button("✏️", key=f"edit_tx_{t['id']}", help="Editar lançamento"):
            st.session_state.edit_tx = t
            st.rerun()

        if a2.button("🗑️", key=f"del_tx_{t['id']}", help="Deletar lançamento"):
            try:
                api_delete(f"/transactions/{t['id']}")
                st.success("Removido.")
                st.rerun()
            except Exception as e:
                st.error(str(e))

def _find_label_by_id(options_map: dict, target_id):
    for label, _id in options_map.items():
        if _id == target_id:
            return label
    # fallback
    return list(options_map.keys())[0] if options_map else None

if st.session_state.edit_tx is not None:
    t = st.session_state.edit_tx

    # seus maps já existem no arquivo:
    # acc_options: { "NomeConta": id }
    # cat_options: { "NomeCategoria (tipo)": id }
    # cat_by_id: { id: category_dict }
    # TYPE_LABEL: { 'income': 'Receita', 'expense': 'Despesa' }
    # (isso já aparece no seu código atual) :contentReference[oaicite:6]{index=6}

    acc_labels = list(acc_options.keys())
    cat_labels = list(cat_options.keys())

    default_acc_label = _find_label_by_id(acc_options, t.get("account_id"))
    default_cat_label = _find_label_by_id(cat_options, t.get("category_id"))

    # Streamlit dialog se existir; se não, fallback expander
    dialog = getattr(st, "dialog", None)

    def _edit_form():
        st.subheader(f"✏️ Editar lançamento #{t['id']}")

        with st.form(f"edit_tx_form_{t['id']}"):
            c1, c2 = st.columns(2)
            with c1:
                new_acc_label = st.selectbox(
                    "Conta",
                    acc_labels,
                    index=acc_labels.index(default_acc_label) if default_acc_label in acc_labels else 0,
                )
            with c2:
                new_cat_label = st.selectbox(
                    "Categoria",
                    cat_labels,
                    index=cat_labels.index(default_cat_label) if default_cat_label in cat_labels else 0,
                )

            new_cat_id = cat_options[new_cat_label]
            new_cat = cat_by_id.get(new_cat_id, {})
            tx_type = new_cat.get("type", "income")
            st.text_input("Tipo (automático pela categoria)", value=TYPE_LABEL.get(tx_type, tx_type), disabled=True)

            # defaults
            try:
                default_amount = float(t.get("amount", 0))
            except Exception:
                default_amount = 0.0

            try:
                y, m, d = map(int, str(t.get("transaction_date")).split("-"))
                default_date = date(y, m, d)
            except Exception:
                default_date = today_br()

            amount = st.number_input("Valor", min_value=0.01, value=max(default_amount, 0.01), step=10.0)
            tx_date = st.date_input("Data", value=default_date, format="DD/MM/YYYY")
            desc = st.text_input("Descrição", value=t.get("description") or "")

            b1, b2 = st.columns(2)
            salvar = b1.form_submit_button("Salvar")
            cancelar = b2.form_submit_button("Cancelar")

        if cancelar:
            st.session_state.edit_tx = None
            st.rerun()

        if salvar:
            try:
                payload = {
                    "account_id": acc_options[new_acc_label],
                    "category_id": new_cat_id,
                    "amount": str(Decimal(str(amount))),      # backend espera Decimal > 0 :contentReference[oaicite:7]{index=7}
                    "transaction_date": tx_date.isoformat(), # backend espera date :contentReference[oaicite:8]{index=8}
                    "description": desc or None,
                }
                api_put(f"/transactions/{t['id']}", payload)
                st.success("Lançamento atualizado!")
                st.session_state.edit_tx = None
                st.rerun()
            except Exception as e:
                st.error(str(e))

    if dialog:
        @st.dialog("Editar lançamento")
        def _dlg():
            _edit_form()
        _dlg()
    else:
        with st.expander("Editar lançamento", expanded=True):
            _edit_form()