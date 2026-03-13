import streamlit as st
from decimal import Decimal
from datetime import datetime
from zoneinfo import ZoneInfo

from api import api_get, api_post, api_delete, api_put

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
    
st.set_page_config(page_title="Contas", page_icon="🏦", layout="wide")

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

st.title("Contas")

# Criar conta
with st.expander("+ Criar nova conta", expanded=True):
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
        initial_balance = st.number_input(
            "Saldo inicial",
            min_value=0.0,
            step=10.0,
            format="%.2f"
        )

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

with st.expander("⇄ Transferir entre contas", expanded=False):
    try:
        accounts_for_transfer = api_get("/accounts/") or []
    except Exception as e:
        st.error(str(e))
        st.stop()

    if len(accounts_for_transfer) < 2:
        st.info("Você precisa de pelo menos 2 contas para transferir.")
    else:
        acc_options = {a["name"]: a["id"] for a in accounts_for_transfer}
        acc_labels = list(acc_options.keys())

        c1, c2, c3 = st.columns(3)
        with c1:
            from_acc = st.selectbox("Conta origem", acc_labels, index=0, key="transfer_from")
        with c2:
            default_to_idx = 1 if len(acc_labels) > 1 else 0
            to_acc = st.selectbox("Conta destino", acc_labels, index=default_to_idx, key="transfer_to")
        with c3:
            amount = st.number_input(
                "Valor",
                min_value=0.01,
                value=0.01,
                step=10.0,
                format="%.2f",
                key="transfer_amount",
            )

        c4, c5 = st.columns(2)
        with c4:
            today_br = datetime.now(ZoneInfo("America/Sao_Paulo")).date()
            tx_date = st.date_input("Data", value=today_br, format="DD/MM/YYYY", key="transfer_date")
        with c5:
            desc = st.text_input("Descrição (opcional)", value="Transferência entre contas", key="transfer_desc")

        if st.button("Transferir entre contas", key="btn_transfer_accounts"):
            if from_acc == to_acc:
                st.error("Origem e destino não podem ser a mesma conta.")
            else:
                payload = {
                    "from_account_id": acc_options[from_acc],
                    "to_account_id": acc_options[to_acc],
                    "amount": str(Decimal(str(amount))),
                    "transaction_date": tx_date.isoformat(),
                    "description": desc or "Transferência entre contas",
                }

                try:
                    response = api_post("/accounts/transfer", payload)
                    st.success(response["message"])
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

# Listar contas
try:
    accounts = api_get("/accounts/") or []
except Exception as e:
    st.error(str(e))
    st.stop()

st.subheader("Suas contas")

if not accounts:
    st.info("Nenhuma conta cadastrada ainda.")
    st.stop()

# ---- estado de edição
if "edit_account" not in st.session_state:
    st.session_state.edit_account = None  # vai guardar o dict da conta selecionada

for acc in accounts:
    with st.container(border=True):
        col1, col2, col3, col4 = st.columns([3, 2, 2, 1])

        col1.write(f"**{acc['name']}**")
        col2.write(f"Tipo: {acc['type']}")
        col3.write(f"Saldo atual: **{format_brl(acc.get('current_balance', 0))}**")
        # Botões lado a lado dentro do col4: EDITAR (esquerda) e DELETAR (direita)
        b1, b2 = col4.columns(2)

        if b1.button("✏️", key=f"edit_{acc['id']}", help="Editar conta"):
            st.session_state.edit_account = acc
            st.rerun()

        if b2.button("🗑️", key=f"del_{acc['id']}", help="Deletar conta"):
            try:
                api_delete(f"/accounts/{acc['id']}")
                st.success("Conta removida.")
                st.rerun()
            except Exception as e:
                st.error(str(e))

# Form de edição (aparece quando clicar no ✏️)
if st.session_state.edit_account is not None:
    acc = st.session_state.edit_account

    # Se sua versão do Streamlit suportar, fica bem melhor como dialog:
    try:
        dialog = st.dialog
    except AttributeError:
        dialog = None

    def _edit_form():
        st.subheader(f"✏️ Editar conta: {acc['name']}")

        with st.form(f"edit_form_{acc['id']}"):
            new_name = st.text_input("Nome", value=acc.get("name", ""))
            new_type = st.selectbox(
                "Tipo",
                ["Conta Corrente", "Poupança", "Cartão de Crédito", "Investimento", "Dinheiro físico"],
                index=max(
                    0,
                    ["Conta Corrente", "Poupança", "Cartão de Crédito", "Investimento", "Dinheiro físico"].index(acc.get("type", "Conta Corrente"))
                    if acc.get("type", "Conta Corrente") in ["Conta Corrente", "Poupança", "Cartão de Crédito", "Investimento", "Dinheiro físico"]
                    else 0
                ),
            )

            c1, c2 = st.columns(2)
            salvar = c1.form_submit_button("Salvar")
            cancelar = c2.form_submit_button("Cancelar")

        if cancelar:
            st.session_state.edit_account = None
            st.rerun()

        if salvar:
            try:
                payload = {"name": new_name, "type": new_type}
                api_put(f"/accounts/{acc['id']}", payload)
                st.success("Conta atualizada!")
                st.session_state.edit_account = None
                st.rerun()
            except Exception as e:
                st.error(str(e))

    if dialog:
        @st.dialog("Editar conta")
        def _dialog():
            _edit_form()

        _dialog()
    else:
        # fallback (caso não tenha st.dialog): mostra um expander no final da página
        with st.expander("Editar conta", expanded=True):
            _edit_form()