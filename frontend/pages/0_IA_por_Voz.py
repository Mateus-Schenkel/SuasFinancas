import os
import re
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


def get_auth_headers():
    token = st.session_state.get("token")
    if not token:
        return {}
    return {"Authorization": f"Bearer {token}"}


def extract_error_message(err: Exception) -> str:
    if isinstance(err, requests.RequestException):
        try:
            response = err.response
            if response is not None:
                data = response.json()
                if isinstance(data, dict) and "detail" in data:
                    return str(data["detail"])
        except Exception:
            pass
        return "Não foi possível conectar ao servidor."
    return str(err)


def post_text_command(text: str):
    url = f"{API_BASE_URL}/ai/text-command"
    response = requests.post(
        url,
        json={"text": text},
        headers={
            **get_auth_headers(),
            "Content-Type": "application/json",
        },
        timeout=60,
    )
    response.raise_for_status()
    return response.json()


def post_voice_command(audio_bytes: bytes, filename: str = "gravacao.wav"):
    url = f"{API_BASE_URL}/ai/voice-command"
    files = {"audio": (filename, audio_bytes, "audio/wav")}
    response = requests.post(
        url,
        files=files,
        headers=get_auth_headers(),
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


def init_state():
    if "ai_chat_messages" not in st.session_state:
        st.session_state.ai_chat_messages = []

    if "chat_started" not in st.session_state:
        st.session_state.chat_started = False

    if "top_prompt_input" not in st.session_state:
        st.session_state.top_prompt_input = ""

    if "chat_continue_input" not in st.session_state:
        st.session_state.chat_continue_input = ""

    if "show_audio_recorder" not in st.session_state:
        st.session_state.show_audio_recorder = False


def add_message(role: str, content: str):
    st.session_state.ai_chat_messages.append({"role": role, "content": content})


def render_chat():
    for msg in st.session_state.ai_chat_messages:
        role = msg["role"]
        content = msg["content"]

        if role == "assistant":
            col_msg, col_space = st.columns([8, 2])
            with col_msg:
                st.markdown(
                    f"""
                    <div class="msg-row msg-left">
                        <div class="msg-bubble assistant-bubble">
                            {content}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            col_space, col_msg = st.columns([2, 8])
            with col_msg:
                st.markdown(
                    f"""
                    <div class="msg-row msg-right">
                        <div class="msg-bubble user-bubble">
                            {content}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )


def dedupe_repeated_reply(text: str) -> str:
    if not text:
        return text

    cleaned = " ".join(text.split()).strip()
    parts = cleaned.split(" ")

    if len(parts) >= 6 and len(parts) % 2 == 0:
        half = len(parts) // 2
        first = " ".join(parts[:half]).strip(" .")
        second = " ".join(parts[half:]).strip(" .")
        if first and first == second:
            return first + "."

    match = re.match(r"^(.*?)\s+\1([.!?])?$", cleaned)
    if match:
        base = match.group(1).strip(" .")
        return base + "."

    return cleaned


def process_user_message(user_text: str):
    add_message("user", user_text)

    try:
        with st.spinner("Pensando..."):
            result = post_text_command(user_text)

        assistant_reply = result.get("message") or "Recebi seu comando, mas não consegui montar uma resposta."
        assistant_reply = dedupe_repeated_reply(assistant_reply)

        add_message("assistant", assistant_reply)
        st.session_state.chat_started = True
        st.session_state.show_audio_recorder = False
        st.rerun()

    except Exception as e:
        add_message("assistant", f"Erro ao processar sua solicitação: {extract_error_message(e)}")
        st.session_state.chat_started = True
        st.session_state.show_audio_recorder = False
        st.rerun()


def process_voice_message(audio_bytes: bytes):
    try:
        with st.spinner("Transcrevendo e processando áudio..."):
            result = post_voice_command(audio_bytes, filename="comando.wav")

        transcript = result.get("transcript", "Áudio enviado").strip()
        assistant_reply = result.get("message") or "Recebi seu áudio, mas não consegui montar uma resposta."
        assistant_reply = dedupe_repeated_reply(assistant_reply)

        if transcript:
            add_message("user", f"🎙️ {transcript}")
        add_message("assistant", assistant_reply)

        st.session_state.chat_started = True
        st.session_state.show_audio_recorder = False
        st.rerun()

    except Exception as e:
        add_message("assistant", f"Erro ao processar o áudio: {extract_error_message(e)}")
        st.session_state.chat_started = True
        st.session_state.show_audio_recorder = False
        st.rerun()

def submit_top_prompt():
    prompt_to_send = st.session_state.get("top_prompt_input", "").strip()
    if not prompt_to_send:
        return
    process_user_message(prompt_to_send)

st.set_page_config(page_title="Assistente IA", page_icon="🤖", layout="wide")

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

init_state()

st.markdown(
    """
    <style>
    .chat-shell {
        max-width: 900px;
        margin: 0 auto;
        padding-bottom: 24px;
    }

    .page-title {
        text-align: center;
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 4px;
    }

    .page-subtitle {
        text-align: center;
        color: #6b7280;
        margin-bottom: 26px;
    }

    .top-input-wrap {
        max-width: 900px;
        margin: 0 auto 24px auto;
    }

    .composer-wrap {
        margin-top: 18px;
        margin-bottom: 6px;
    }

    /* Botões mais equilibrados */
    div.stButton > button {
        min-height: 68px;
        border-radius: 10px;
        font-size: 22px;
        padding-top: 0.2rem;
        padding-bottom: 0.2rem;
    }

    /* Wrapper inteiro do text_input */
    div[data-testid="stTextInput"] > div {
        min-height: 68px;
    }

    /* Caixa cinza / container visual */
    div[data-testid="stTextInput"] > div > div {
        min-height: 68px;
        border-radius: 10px;
        display: flex;
        align-items: center;
    }

    /* Input de texto um pouco mais alto */
    div[data-testid="stTextInput"] input {
        min-height: 68px;
        border-radius: 10px;
    }

    .msg-row {
        display: flex;
        width: 100%;
        margin-bottom: 10px;
    }

    .msg-left {
        justify-content: flex-start;
    }

    .msg-right {
        justify-content: flex-end;
    }

    .msg-bubble {
        padding: 12px 16px;
        border-radius: 16px;
        max-width: 100%;
        word-wrap: break-word;
        line-height: 1.45;
        font-size: 1rem;
    }

    .assistant-bubble {
        background: #f3f4f6;
        color: #1f2937;
        border-top-left-radius: 6px;
    }

    .user-bubble {
        background: #dbeafe;
        color: #1e3a8a;
        border-top-right-radius: 6px;
    }

    </style>
    """,
    unsafe_allow_html=True
)

col_left, col_center, col_right = st.columns([3, 8, 3])

with col_center:
    st.markdown('<div class="chat-shell">', unsafe_allow_html=True)
    st.markdown('<div class="page-title">Assistente IA</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-subtitle">Peça ajuda para lançar despesas, criar categorias e realizar transferências.</div>',
        unsafe_allow_html=True
    )

    # Tela inicial
    if not st.session_state.chat_started:
        st.markdown('<div class="top-input-wrap">', unsafe_allow_html=True)

        # MODO ÁUDIO: substitui o input de texto
        if st.session_state.show_audio_recorder:
            col_cancel, col_audio, col_send = st.columns([0.7, 6, 0.7])

            with col_cancel:
                cancel_audio = st.button("✕", use_container_width=True, key="cancel_audio_btn_inline")

            with col_audio:
                audio_value = st.audio_input(
                    "Grave seu comando",
                    label_visibility="collapsed",
                    key="chat_audio_input_inline"
                )

            with col_send:
                send_audio = st.button("↑", use_container_width=True, key="send_audio_btn_inline")

            if cancel_audio:
                st.session_state.show_audio_recorder = False
                st.rerun()

            if send_audio:
                if audio_value is None:
                    st.warning("Grave um áudio antes de enviar.")
                else:
                    process_voice_message(audio_value.read())

        # MODO TEXTO: padrão
        else:
            col_mic, col_input, col_send = st.columns([0.7, 6, 0.7])

            with col_mic:
                mic_clicked = st.button("🎙️", use_container_width=True, key="open_audio_btn_inline")

            with col_input:
                prompt = st.text_input(
                    "Mensagem",
                    placeholder="Digite sua mensagem para continuar conversando",
                    label_visibility="collapsed",
                    key="chat_continue_input"
                )

            with col_send:
                send_text = st.button("↑", use_container_width=True, key="send_text_btn_inline")

            if mic_clicked:
                st.session_state.show_audio_recorder = True
                st.rerun()

            if send_text:
                prompt_to_send = prompt.strip()
                if not prompt_to_send:
                    st.warning("Digite uma mensagem antes de enviar.")
                else:
                    process_user_message(prompt_to_send)

        st.markdown("</div>", unsafe_allow_html=True)

    # Chat aberto
    if st.session_state.chat_started:
        render_chat()

        st.markdown('<div class="composer-wrap">', unsafe_allow_html=True)

        # MODO ÁUDIO: substitui o input de texto
        if st.session_state.show_audio_recorder:
            col_cancel, col_audio, col_send = st.columns([0.7, 6, 0.7])

            with col_cancel:
                cancel_audio = st.button("✕", use_container_width=True, key="cancel_audio_btn_inline")

            with col_audio:
                audio_value = st.audio_input(
                    "Grave seu comando",
                    label_visibility="collapsed",
                    key="chat_audio_input_inline"
                )

            with col_send:
                send_audio = st.button("↑", use_container_width=True, key="send_audio_btn_inline")

            if cancel_audio:
                st.session_state.show_audio_recorder = False
                st.rerun()

            if send_audio:
                if audio_value is None:
                    st.warning("Grave um áudio antes de enviar.")
                else:
                    process_voice_message(audio_value.read())

        # MODO TEXTO: padrão
        else:
            col_mic, col_input, col_send = st.columns([0.7, 6, 0.7])

            with col_mic:
                mic_clicked = st.button("🎙️", use_container_width=True, key="open_audio_btn_inline")

            with col_input:
                prompt = st.text_input(
                    "Mensagem",
                    placeholder="Digite sua mensagem para continuar conversando",
                    label_visibility="collapsed",
                    key="chat_continue_input"
                )

            with col_send:
                send_text = st.button("↑", use_container_width=True, key="send_text_btn_inline")

            if mic_clicked:
                st.session_state.show_audio_recorder = True
                st.rerun()

            if send_text:
                prompt_to_send = prompt.strip()
                if not prompt_to_send:
                    st.warning("Digite uma mensagem antes de enviar.")
                else:
                    process_user_message(prompt_to_send)

        st.markdown("</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)