from datetime import date, datetime

import streamlit as st
import plotly.express as px

from api import login, register, forgot_password, reset_password, fetch_kpis, fetch_cashflow
from ui_utils import extract_error_message, check_password_strength
    
# -----------------------------
# UI helpers
# -----------------------------
def apply_login_css():
    st.markdown(
        """
        <style>
          [data-testid="stSidebar"] { display: none; }
          [data-testid="collapsedControl"] { display: none; }

          div.block-container {
            max-width: 1000px;
            margin: 0 auto;
            padding-top: 2.5rem;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )

def fmt_brl(v: float) -> str:
    try:
        return f"R$ {float(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return "R$ 0,00"


def fmt_pct(v: float) -> str:
    try:
        return f"{float(v):.2f}%"
    except Exception:
        return "0,00%"


def render_kpi_card(title: str, value: str, color: str):
    st.markdown(
        f"""
        <div style="
            background-color: #ffffff;
            padding: 18px;
            border-radius: 12px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.15);
            text-align: center;
            border: 1px solid #e6e6e6;
            min-height: 98px;
        ">
            <h5 style="margin: 0 0 8px 0;">{title}</h5>
            <h3 style="color: {color}; margin: 0;">{value}</h>
        </div>
        """,
        unsafe_allow_html=True,
    )


# -----------------------------
# Cache (token entra só para “chavear” o cache por usuário)
# -----------------------------
@st.cache_data(ttl=30)
def fetch_kpis_cached(token: str, mes: int, ano: int):
    return fetch_kpis(mes, ano)


@st.cache_data(ttl=30)
def fetch_cashflow_cached(token: str, mes: int, ano: int):
    return fetch_cashflow(mes, ano)


def go_to_dashboard(message: str | None = None):
    st.session_state.view = "dashboard"
    st.cache_data.clear()
    if message:
        st.session_state.flash = message
    st.rerun()


def render_dashboard():
    nome = st.session_state.get("user_name", "")
    st.title(f"Olá, {nome}" if nome else "Olá")

    today = date.today()
    anos = list(range(today.year - 2, today.year + 1))

    col_f1, col_f2, _ = st.columns([1, 1, 7])
    with col_f1:
        mes = st.selectbox("Mês", list(range(1, 13)), index=today.month - 1, key="dash_mes")
    with col_f2:
        ano = st.selectbox("Ano", anos, index=anos.index(today.year), key="dash_ano")

    # --- KPIs
    try:
        with st.spinner("Carregando indicadores..."):
            kpis = fetch_kpis_cached(st.session_state.token, mes, ano)
    except Exception as e:
        st.error(extract_error_message(e))
        return

    fim = kpis.get("data_fim_periodo")
    today2 = date.today()

    if mes == today2.month and ano == today2.year:
        ref = kpis.get("data_ate_hoje")
        label = "Saldo até hoje"
        if isinstance(ref, str) and len(ref) >= 10:
            label = f"Saldo em {ref[8:10]}/{ref[5:7]}/{ref[0:4]}"
        valor = kpis.get("saldo_ate_hoje", 0.0)
        cor = "#1a73e8"
    else:
        label = "Saldo fim do mês"
        if isinstance(fim, str) and len(fim) >= 10:
            label = f"Saldo em {fim[8:10]}/{fim[5:7]}/{fim[0:4]}"
        valor = kpis.get("saldo_fim_periodo", 0.0)
        cor = "#0f766e"

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        render_kpi_card(label, fmt_brl(valor), cor)
    with col2:
        render_kpi_card("Receitas", fmt_brl(kpis.get("receitas_mes", 0.0)), "#28a745")
    with col3:
        render_kpi_card("Despesas", fmt_brl(kpis.get("despesas_mes", 0.0)), "#ff7f0e")
    with col4:
        economia = kpis.get("economia_mes", 0.0)
        pct = kpis.get("pct_economia", 0.0)
        render_kpi_card(
            "Economia",
            f"""
            <div style='display:flex; align-items:baseline; justify-content:center; gap:8px;'>
                <span>{fmt_brl(economia)}</span>
                <span style='font-size:14px; font-weight:500;'>{fmt_pct(pct)}</span>
            </div>
            """,
            "#6f42c1",
        )
    with col5:
        render_kpi_card("Maior Despesa", fmt_brl(kpis.get("maior_despesa", 0.0)), "#dc3545")

    st.divider()
    st.subheader("Detalhes")

    # --- Cashflow
    try:
        with st.spinner("Carregando evolução do saldo..."):
            cashflow = fetch_cashflow_cached(st.session_state.token, mes, ano)
    except Exception as e:
        st.error(extract_error_message(e))
        return

    if not cashflow:
        st.info("Sem dados de saldo para o período selecionado.")
        return

    def parse_iso_date(d: str) -> str:
        if not d:
            return ""
        if "T" in d:
            return datetime.fromisoformat(d).date().isoformat()
        return d

    cashflow_norm = [
        {"data": parse_iso_date(p.get("data")), "saldo": float(p.get("saldo", 0.0))}
        for p in cashflow
        if p.get("data") is not None
    ]
    cashflow_norm.sort(key=lambda x: x["data"])

    fig = px.line(cashflow_norm, x="data", y="saldo", markers=True)
    fig.update_traces(text=[p["saldo"] for p in cashflow_norm], textposition="top center")

    y_max = max(p["saldo"] for p in cashflow_norm) if cashflow_norm else 0.0
    fig.update_yaxes(range=[0, y_max * 1.15 if y_max > 0 else 1])

    fig.update_layout(
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        xaxis=dict(title=None, showgrid=False),
        yaxis=dict(title=None, showgrid=False, showticklabels=False),
        margin=dict(l=30, r=30, t=30, b=40),
        height=260,
    )

    st.plotly_chart(fig, use_container_width=True)


def render_login(page_placeholder):
    apply_login_css()

    with page_placeholder.container():
        _, center, _ = st.columns([1, 2, 1])
        with center:
            st.header("Acesso")
            tab1, tab2, tab3 = st.tabs(["Login", "Criar conta", "Esqueci minha senha"])

            # LOGIN
            with tab1:
                with st.form("login_form"):
                    st.markdown(
                        """
                        <style>
                        div[data-testid="InputInstructions"] { display: none; }
                        </style>
                        """,
                        unsafe_allow_html=True,
                    )
                    email = st.text_input("Email")
                    password = st.text_input("Senha", type="password")
                    submitted = st.form_submit_button("Entrar")

                if submitted:
                    try:
                        data = login(email, password)
                        st.session_state.token = data["access_token"]
                        st.session_state.user_name = data.get("name", "usuário")
                        page_placeholder.empty()
                        go_to_dashboard("Entrando...")
                    except Exception as e:
                        st.error(extract_error_message(e))

            # REGISTER
            with tab2:
                with st.form("register_form"):
                    name = st.text_input("Nome")
                    email = st.text_input("Email", key="reg_email")
                    password = st.text_input(
                        "Senha",
                        type="password",
                        key="reg_pass",
                        help="A senha deve ter pelo menos 6 caracteres, 1 letra maiúscula, 1 número e 1 caractere especial.",
                    )
                    confirm_password = st.text_input("Confirmar senha", type="password", key="reg_pass2")
                    submitted = st.form_submit_button("Criar conta")

                if submitted:
                    if password != confirm_password:
                        st.error("As senhas não conferem.")
                    else:
                        pw_errors = check_password_strength(password)
                        if pw_errors:
                            st.error(pw_errors[0])
                        else:
                            try:
                                register(name, email, password)
                                st.success("Conta criada! Agora faça login.")
                            except Exception as e:
                                st.error(extract_error_message(e))

            # FORGOT / RESET (token)
            with tab3:
                st.subheader("Recuperar senha")
                st.caption("Informe seu e-mail para receber um link/token de redefinição.")

                with st.form("forgot_form"):
                    fp_email = st.text_input("Email", key="fp_email")
                    send = st.form_submit_button("Enviar")

                if send:
                    try:
                        data = forgot_password(fp_email)
                        st.success("Se o email existir, um link foi enviado.")
                        if data and data.get("token"):
                            st.info("DEV: token retornado pelo backend (apenas para testes).")
                            st.code(data["token"])
                    except Exception as e:
                        st.error(extract_error_message(e))

                st.divider()

                st.subheader("Redefinir senha")
                with st.form("reset_form"):
                    token = st.text_input("Token")
                    new_password = st.text_input("Nova senha", type="password")
                    confirm_new_password = st.text_input("Confirmar nova senha", type="password")
                    reset_btn = st.form_submit_button("Redefinir senha")

                if reset_btn:
                    if new_password != confirm_new_password:
                        st.error("As senhas não conferem.")
                    else:
                        pw_errors = check_password_strength(new_password)
                        if pw_errors:
                            st.error(pw_errors[0])
                        else:
                            try:
                                reset_password(token, new_password)
                                st.success("Senha redefinida! Agora faça login.")
                            except Exception as e:
                                st.error(extract_error_message(e))


def main():
    st.set_page_config(page_title="SuasFinanças", page_icon="💰", layout="wide")

    if "token" not in st.session_state:
        st.session_state.token = None
    if "view" not in st.session_state:
        st.session_state.view = "dashboard" if st.session_state.token else "login"
    if "flash" not in st.session_state:
        st.session_state.flash = None
    if "user_name" not in st.session_state:
        st.session_state.user_name = ""

    page = st.empty()

    if st.session_state.flash:
        try:
            st.toast(st.session_state.flash)
        except Exception:
            st.info(st.session_state.flash)
        st.session_state.flash = None

    if not st.session_state.token:
        st.session_state.view = "login"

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

    if st.session_state.view == "login":
        render_login(page)
        st.stop()

    with page.container():
        render_dashboard()
    
if __name__ == "__main__":
    main()