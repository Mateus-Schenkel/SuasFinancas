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
    # Carregar contas (já existe abaixo, mas aqui a gente precisa antes)
    try:
        accounts_for_transfer = api_get("/accounts/") or []
        categories = api_get("/categories") or []
    except Exception as e:
        st.error(str(e))
        st.stop()

    if len(accounts_for_transfer) < 2:
        st.info("Você precisa de pelo menos 2 contas para transferir.")
    else:
        acc_options = {a["name"]: a["id"] for a in accounts_for_transfer}
        acc_labels = list(acc_options.keys())

        def find_cat_id(name_contains: str, expected_type: str):
            for c in categories:
                if name_contains.lower() in c["name"].lower() and c["type"] == expected_type:
                    return c["id"]
            return None

        cat_out_id = find_cat_id("Transferência Saída", "expense")
        cat_in_id  = find_cat_id("Transferência Entrada", "income")

        if cat_out_id is None or cat_in_id is None:
            st.warning(
                "Crie duas categorias antes:\n"
                "- Uma categoria com nome contendo 'Transferência Saída' e tipo **Despesa**\n"
                "- Outra categoria com nome contendo 'Transferência Entrada' e tipo **Receita**"
            )
        else:
            c1, c2, c3 = st.columns(3)
            with c1:
                from_acc = st.selectbox("Conta origem", acc_labels, index=0)
            with c2:
                default_to_idx = 1 if len(acc_labels) > 1 else 0
                to_acc = st.selectbox("Conta destino", acc_labels, index=default_to_idx)
            with c3:
                amount = st.number_input(
                "Valor",
                min_value=0.01,
                value=0.01,
                step=10.0,
                format="%.2f"
            )

            c4, c5 = st.columns(2)
            with c4:
                today_br = datetime.now(ZoneInfo("America/Sao_Paulo")).date()
                tx_date = st.date_input("Data", value=today_br, format="DD/MM/YYYY")
            with c5:
                desc = st.text_input("Descrição (opcional)", value="Transferência entre contas")

            if st.button("Transferir"):
                if from_acc == to_acc:
                    st.error("Origem e destino não podem ser a mesma conta.")
                else:
                    amt = str(Decimal(str(amount)))
                    when = tx_date.isoformat()

                    payload_out = {
                        "account_id": acc_options[from_acc],
                        "category_id": cat_out_id,
                        "amount": amt,
                        "transaction_date": when,
                        "description": f"{desc} (para {to_acc})" if desc else None,
                    }
                    payload_in = {
                        "account_id": acc_options[to_acc],
                        "category_id": cat_in_id,
                        "amount": amt,
                        "transaction_date": when,
                        "description": f"{desc} (de {from_acc})" if desc else None,
                    }

                    try:
                        api_post("/transactions", payload_out)
                        api_post("/transactions", payload_in)
                        st.success("Transferência registrada!")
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