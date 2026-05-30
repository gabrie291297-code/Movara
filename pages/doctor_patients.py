"""Pacientes do médico — lista e visão clínica resumida."""

import streamlit as st

st.set_page_config(page_title="Pacientes · MOVARA", page_icon="🧑‍⚕️", layout="wide")

from services.session import require_role
from services.professional_service import pacientes_da_empresa, historico_medico
from services.patient_service import imc, classificacao_imc
from components.sidebar import render_sidebar

user = require_role("medico")
render_sidebar()

st.title("🧑‍⚕️ Meus Pacientes")

pacientes = pacientes_da_empresa(user["company_id"])
if not pacientes:
    st.info("Nenhum paciente na empresa.")
    st.stop()

busca = st.text_input("🔍 Buscar por nome")
filtrados = [p for p in pacientes if busca.lower() in p["nome"].lower()] if busca else pacientes

st.caption(f"{len(filtrados)} paciente(s)")
for p in filtrados:
    imc_val = imc(p["peso_kg"], p["altura_cm"])
    n_pront = len(historico_medico(p["patient_id"]))
    with st.container(border=True):
        col1, col2, col3 = st.columns(3)
        col1.markdown(f"**{p['nome']}**")
        col1.caption(p["email"])
        col2.markdown(f"IMC: {imc_val or '—'}")
        col2.caption(classificacao_imc(imc_val))
        col3.markdown(f"Prontuários: {n_pront}")
        col3.caption(f"Objetivo: {p['objetivo'] or '—'}")
