"""Painel do médico — KPIs clínicos."""

import streamlit as st

st.set_page_config(page_title="Painel Médico · MOVARA", page_icon="🏠", layout="wide")

from services.session import require_role
from services.professional_service import kpis_medico, pacientes_da_empresa, historico_medico
from components.sidebar import render_sidebar

user = require_role("medico")
render_sidebar()

st.title("🏠 Painel Médico")

k = kpis_medico(user["company_id"], user["id"])
c1, c2, c3, c4 = st.columns(4)
c1.metric("Pacientes ativos", k["pacientes"])
c2.metric("Prontuários", k["prontuarios"])
c3.metric("Consultas", k["consultas"])
c4.metric("Encaminhamentos", k["encaminhamentos"])

st.divider()
st.subheader("Pacientes recentes com prontuário")

pacientes = pacientes_da_empresa(user["company_id"])
algum = False
for p in pacientes:
    hist = historico_medico(p["patient_id"])
    if hist:
        algum = True
        with st.container(border=True):
            st.markdown(f"**{p['nome']}** — último: {hist[0]['data']}")
            if hist[0]["diagnostico"]:
                st.caption(f"Diagnóstico: {hist[0]['diagnostico']}")
if not algum:
    st.info("Nenhum prontuário registrado ainda.")
