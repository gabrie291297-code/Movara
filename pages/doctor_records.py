"""Prontuários — médico registra e consulta o histórico clínico do paciente."""

import streamlit as st

st.set_page_config(page_title="Prontuários · MOVARA", page_icon="📋", layout="wide")

from services.session import require_role
from services.professional_service import (
    pacientes_da_empresa, registrar_prontuario, historico_medico,
)
from components.sidebar import render_sidebar

user = require_role("medico")
render_sidebar()

st.title("📋 Prontuários")

pacientes = pacientes_da_empresa(user["company_id"])
if not pacientes:
    st.info("Nenhum paciente na empresa.")
    st.stop()

nome_sel = st.selectbox("Paciente", [p["nome"] for p in pacientes])
p = next(x for x in pacientes if x["nome"] == nome_sel)

with st.expander("➕ Novo registro de prontuário", expanded=False):
    with st.form("novo_pront", clear_on_submit=True):
        queixa = st.text_input("Queixa principal")
        historico = st.text_area("Histórico clínico")
        diagnostico = st.text_input("Diagnóstico")
        prescricao = st.text_area("Prescrição")
        encaminhamento = st.text_input("Encaminhamento")
        if st.form_submit_button("Salvar prontuário", type="primary"):
            registrar_prontuario(p["patient_id"], user["company_id"], user["id"], {
                "queixa": queixa, "historico": historico, "diagnostico": diagnostico,
                "prescricao": prescricao, "encaminhamento": encaminhamento,
            })
            st.success("Prontuário registrado!")
            st.rerun()

st.subheader(f"Histórico de {p['nome']}")
hist = historico_medico(p["patient_id"])
if not hist:
    st.caption("Sem prontuários registrados.")
for r in hist:
    with st.container(border=True):
        st.markdown(f"**{r['data']}**")
        if r["queixa"]:
            st.markdown(f"*Queixa:* {r['queixa']}")
        if r["diagnostico"]:
            st.markdown(f"*Diagnóstico:* {r['diagnostico']}")
        if r["prescricao"]:
            st.markdown(f"*Prescrição:* {r['prescricao']}")
        if r["encaminhamento"]:
            st.caption(f"➡️ Encaminhado para: {r['encaminhamento']}")
