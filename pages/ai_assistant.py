"""IA MOVARA — insights automáticos e mini-chat baseado nos dados do paciente."""

import streamlit as st

st.set_page_config(page_title="IA MOVARA · MOVARA", page_icon="🤖", layout="wide")

from services.session import require_role
from services.patient_service import get_patient_by_user
from services.ai_service import gerar_insights, responder_pergunta
from components.sidebar import render_sidebar

user = require_role("paciente")
render_sidebar()

st.title("🤖 IA MOVARA")
st.caption("Análise inteligente da sua evolução — gerada a partir dos seus dados reais.")

p = get_patient_by_user(user["id"])

st.subheader("Seus insights")
insights = gerar_insights(p["id"])
cores = {"positivo": "#dcfce7", "atencao": "#fef9c3", "alerta": "#fee2e2"}
for ins in insights:
    bg = cores.get(ins["tipo"], "#f1f5f9")
    st.markdown(
        f"<div style='background:{bg};padding:12px 16px;border-radius:10px;margin-bottom:8px'>"
        f"{ins['icone']} {ins['texto']}</div>",
        unsafe_allow_html=True,
    )

st.divider()
st.subheader("Pergunte à IA")
st.caption("Ex.: 'como está meu peso?', 'minha frequência de treino', 'estou bebendo água suficiente?'")

if "ai_chat" not in st.session_state:
    st.session_state.ai_chat = []

for autor, msg in st.session_state.ai_chat:
    with st.chat_message(autor):
        st.write(msg)

pergunta = st.chat_input("Digite sua pergunta...")
if pergunta:
    st.session_state.ai_chat.append(("user", pergunta))
    resposta = responder_pergunta(p["id"], pergunta)
    st.session_state.ai_chat.append(("assistant", resposta))
    st.rerun()
