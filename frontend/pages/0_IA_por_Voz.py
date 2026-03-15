import streamlit as st
import requests
import os
import json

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

    files = {
        "audio": (filename, audio_bytes, "audio/wav")
    }

    response = requests.post(
        url,
        files=files,
        headers=get_auth_headers(),
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


st.set_page_config(page_title="IA por Voz", page_icon="🎙️", layout="wide")

if not st.session_state.get("token"):
    st.warning("Você precisa estar logado.")
    st.stop()

st.title("🎙️ IA por Voz")
st.caption("Teste comandos em linguagem natural para o SuasFinanças.")

tab1, tab2 = st.tabs(["⌨️ Comando por texto", "🎤 Comando por voz"])

with tab1:
    st.subheader("Enviar comando por texto")

    text_command = st.text_area(
        "Digite um comando",
        placeholder="Ex.: lança 42 reais de almoço hoje na Nubank",
        height=120,
    )

    if st.button("Executar comando em texto", use_container_width=True):
        if not text_command.strip():
            st.error("Digite um comando antes de enviar.")
        else:
            try:
                with st.spinner("Processando comando..."):
                    result = post_text_command(text_command.strip())

                st.success(result.get("message", "Comando processado com sucesso."))

                st.markdown("### Resultado")
                st.write("**Transcrição / comando:**", result.get("transcript"))
                st.write("**Ação:**", result.get("action"))

                interpreted_tool = result.get("interpreted_tool")
                if interpreted_tool:
                    st.markdown("### Tool interpretada")
                    st.json(interpreted_tool)

                data = result.get("data")
                if data:
                    st.markdown("### Dados retornados")
                    st.json(data)

                if not result.get("success", False):
                    st.warning("A IA não executou nenhuma ação automática.")

            except Exception as e:
                st.error(extract_error_message(e))

with tab2:
    st.subheader("Enviar comando por voz")

    audio_value = st.audio_input("Grave seu comando")

    if audio_value is not None:
        st.audio(audio_value)

    if st.button("Executar comando em voz", use_container_width=True):
        if audio_value is None:
            st.error("Grave um áudio antes de enviar.")
        else:
            try:
                with st.spinner("Transcrevendo e processando áudio..."):
                    audio_bytes = audio_value.read()
                    result = post_voice_command(audio_bytes, filename="comando.wav")

                st.success(result.get("message", "Comando processado com sucesso."))

                st.markdown("### Resultado")
                st.write("**Transcrição:**", result.get("transcript"))
                st.write("**Ação:**", result.get("action"))

                interpreted_tool = result.get("interpreted_tool")
                if interpreted_tool:
                    st.markdown("### Tool interpretada")
                    st.json(interpreted_tool)

                data = result.get("data")
                if data:
                    st.markdown("### Dados retornados")
                    st.json(data)

                if not result.get("success", False):
                    st.warning("A IA não executou nenhuma ação automática.")

            except Exception as e:
                st.error(extract_error_message(e))