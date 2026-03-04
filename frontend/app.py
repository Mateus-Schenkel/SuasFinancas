import os
import re
from datetime import date, datetime

import requests
import streamlit as st
import plotly.express as px

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
SPECIAL_CHARS_REGEX = r"[!@#$%^&*(),.?\":{}|<>]"


def _safe_json(resp: requests.Response):
    try:
        return resp.json()
    except Exception:
        return None


def _raise_api_error(resp: requests.Response, data):
    if isinstance(data, dict) and "detail" in data:
        detail = data["detail"]

        if isinstance(detail, list) and len(detail) > 0:
            first = detail[0]
            if isinstance(first, dict):
                return ValueError(first.get("msg", "Erro de validação."))
            return ValueError("Erro de validação.")

        if isinstance(detail, str):
            return ValueError(detail)

    return ValueError(resp.text or f"Erro HTTP {resp.status_code}")


def extract_error_message(err: Exception) -> str:
    if isinstance(err, ValueError):
        return str(err)

    if isinstance(err, requests.RequestException):
        return "Não foi possível conectar ao servidor. Tente novamente."

    return str(err)


def check_password_strength(pw: str) -> list[str]:
    errors = []
    if len(pw) < 6:
        errors.append("A senha deve ter pelo menos 6 caracteres.")
    if len(pw.encode("utf-8")) > 72:
        errors.append("Senha muito longa (máximo 72 bytes).")
    if not re.search(r"[A-Z]", pw):
        errors.append("A senha deve conter pelo menos 1 letra maiúscula.")
    if not re.search(r"[0-9]", pw):
        errors.append("A senha deve conter pelo menos 1 número.")
    if not re.search(SPECIAL_CHARS_REGEX, pw):
        errors.append("A senha deve conter pelo menos 1 caractere especial.")
    return errors

# -----------------------------
# Auth / API calls
# -----------------------------
def login(email: str, password: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/login",
        json={"email": email, "password": password},
        timeout=10,
    )
    data = _safe_json(resp)
    if resp.status_code != 200:
        raise _raise_api_error(resp, data)
    return data


def register(name: str, email: str, password: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/register",
        json={"name": name, "email": email, "password": password},
        timeout=10,
    )
    data = _safe_json(resp)
    if resp.status_code not in (200, 201):
        raise _raise_api_error(resp, data)
    return data


def forgot_password(email: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/forgot-password",
        json={"email": email},
        timeout=10,
    )
    data = _safe_json(resp)
    if resp.status_code != 200:
        raise _raise_api_error(resp, data)
    return data


def reset_password(token: str, new_password: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/reset-password",
        json={"token": token, "new_password": new_password},
        timeout=10,
    )
    data = _safe_json(resp)
    if resp.status_code != 200:
        raise _raise_api_error(resp, data)
    return data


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


def render_sidebar_logged():
    with st.sidebar:
        st.title("💰 SuasFinanças")
        st.success("Logado")
        if st.button("Sair"):
            go_to_login("Você saiu da sua conta.")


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
            <h2 style="color: {color}; margin: 0;">{value}</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )


# -----------------------------
# Dashboard API
# -----------------------------
def fetch_kpis(token: str, mes: int, ano: int) -> dict:
    resp = requests.get(
        f"{API_BASE_URL}/dashboard/kpis",
        headers={"Authorization": f"Bearer {token}"},
        params={"mes": mes, "ano": ano},
        timeout=10,
    )
    data = _safe_json(resp)
    if resp.status_code != 200:
        raise _raise_api_error(resp, data)
    return data or {}


def fetch_cashflow(token: str, mes: int, ano: int) -> list[dict]:
    """
    Espera o backend retornar:
      [{"data":"YYYY-MM-DD","saldo":123.45}, ...]
    """
    resp = requests.get(
        f"{API_BASE_URL}/dashboard/cashflow",
        headers={"Authorization": f"Bearer {token}"},
        params={"mes": mes, "ano": ano},
        timeout=10,
    )
    data = _safe_json(resp)
    if resp.status_code != 200:
        raise _raise_api_error(resp, data)
    return data or []


@st.cache_data(ttl=30)
def fetch_kpis_cached(token: str, mes: int, ano: int):
    return fetch_kpis(token, mes, ano)


@st.cache_data(ttl=30)
def fetch_cashflow_cached(token: str, mes: int, ano: int):
    return fetch_cashflow(token, mes, ano)

def go_to_login(message: str | None = None):
    # limpa sessão e cache e vai para login
    st.session_state.token = None
    st.session_state.view = "login"
    st.cache_data.clear()
    if message:
        st.session_state.flash = message
    st.rerun()


def go_to_dashboard(message: str | None = None):
    st.session_state.view = "dashboard"
    st.cache_data.clear()
    if message:
        st.session_state.flash = message
    st.rerun()
    
def render_dashboard():
    st.title("Dashboard")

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

    # --- Saldo dinâmico (1 card só)
    fim = kpis.get("data_fim_periodo")
    saldo_fim = kpis.get("saldo_fim_periodo", 0.0)

    # label default para "fim do mês"
    label_saldo = "Saldo fim do mês"
    if isinstance(fim, str) and len(fim) >= 10:
        label_saldo = f"Saldo em {fim[8:10]}/{fim[5:7]}/{fim[0:4]}"

    valor_saldo = saldo_fim
    cor_saldo = "#0f766e"

    # se estiver no mês/ano atual, mostra saldo atual
    today = date.today()
    # se mês/ano atual: saldo até hoje
    if mes == today.month and ano == today.year:
        ref = kpis.get("data_ate_hoje")  # "YYYY-MM-DD"
        label = "Saldo até hoje"
        if isinstance(ref, str) and len(ref) >= 10:
            label = f"Saldo em {ref[8:10]}/{ref[5:7]}/{ref[0:4]}"
        valor = kpis.get("saldo_ate_hoje", 0.0)
        cor = "#1a73e8"
    else:
        fim = kpis.get("data_fim_periodo")
        label = "Saldo fim do mês"
        if isinstance(fim, str) and len(fim) >= 10:
            label = f"Saldo em {fim[8:10]}/{fim[5:7]}/{fim[0:4]}"
        valor = kpis.get("saldo_fim_periodo", 0.0)
        cor = "#0f766e"

    # --- Cards (agora são 5)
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
            f"{fmt_brl(economia)}<br/><span style='font-size:16px'>{fmt_pct(pct)}</span>",
            "#6f42c1",
        )

    with col5:
        render_kpi_card("Maior Despesa", fmt_brl(kpis.get("maior_despesa", 0.0)), "#dc3545")

    st.divider()
    st.subheader("Detalhes")

    # --- Gráfico: evolução do saldo consolidado (cashflow)
    try:
        with st.spinner("Carregando evolução do saldo..."):
            cashflow = fetch_cashflow_cached(st.session_state.token, mes, ano)
    except Exception as e:
        st.error(extract_error_message(e))
        return

    if not cashflow:
        st.info("Sem dados de saldo para o período selecionado.")
        return

    # Garantir tipos e ordenação
    def parse_iso_date(d: str) -> str:
        # mantém como string ISO pro plotly; se vier com horário, corta para a data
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
    fig.update_traces(
        text=[p["saldo"] for p in cashflow_norm],
        textposition="top center",
    )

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

            # -------- LOGIN --------
            with tab1:
                with st.form("login_form"):
                    st.markdown("""
                    <style>
                    /* Esconde o "Press Enter to submit form" (pode variar conforme a versão do Streamlit) */
                    div[data-testid="InputInstructions"] { display: none; }
                    </style>
                    """, unsafe_allow_html=True)
                    email = st.text_input("Email")
                    password = st.text_input("Senha", type="password")
                    submitted = st.form_submit_button("Entrar")

                if submitted:
                    try:
                        data = login(email, password)
                        st.session_state.token = data["access_token"]

                        # limpa a tela de login IMEDIATAMENTE (reduz flicker)
                        page_placeholder.empty()

                        # vai para dashboard
                        go_to_dashboard("Entrando...")
                    except Exception as e:
                        st.error(extract_error_message(e))

            # -------- REGISTER --------
            with tab2:
                with st.form("register_form"):
                    name = st.text_input("Nome")
                    email = st.text_input("Email", key="reg_email")
                    password = st.text_input("Senha", type="password", key="reg_pass", help="A senha deve ter pelo menos 6 caracteres, 1 letra maiúscula, 1 número e 1 caractere especial.")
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

            # -------- FORGOT / RESET --------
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
                    new_password = st.text_input("Nova senha", type="password", help="A senha deve ter pelo menos 6 caracteres, 1 letra maiúscula, 1 número e 1 caractere especial.")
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

    # estados iniciais
    if "token" not in st.session_state:
        st.session_state.token = None
    if "view" not in st.session_state:
        st.session_state.view = "dashboard" if st.session_state.token else "login"
    if "flash" not in st.session_state:
        st.session_state.flash = None

    # placeholder único: evita que telas "misturem" em transições
    page = st.empty()

    # toast/flash (aparece 1 vez)
    if st.session_state.flash:
        # toast é opcional; se sua versão do Streamlit não tiver, troque por st.info()
        try:
            st.toast(st.session_state.flash)
        except Exception:
            st.info(st.session_state.flash)
        st.session_state.flash = None

    # se não tiver token, força login
    if not st.session_state.token:
        st.session_state.view = "login"

    if st.session_state.view == "login":
        render_login(page)
        st.stop()

    # dashboard
    render_sidebar_logged()
    with page.container():
        render_dashboard()


if __name__ == "__main__":
    main()