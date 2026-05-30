"""Painel do fisioterapeuta/nutricionista — KPIs e visão de risco."""

import streamlit as st

st.set_page_config(page_title="Painel Fisio · MOVARA", page_icon="🏠", layout="wide")

from services.session import require_role
from services.professional_service import kpis_fisio, pacientes_da_empresa, historico_fisio
from components.sidebar import render_sidebar
from components.charts import pizza

user = require_role("fisioterapeuta", "nutricionista")
render_sidebar()

titulo = "🏠 Painel do Fisioterapeuta" if user["role"] == "fisioterapeuta" else "🏠 Painel do Nutricionista"
st.title(titulo)

k = kpis_fisio(user["company_id"], user["id"])
c1, c2, c3, c4 = st.columns(4)
c1.metric("Pacientes ativos", k["pacientes"])
c2.metric("Meus registros", k["registros"])
c3.metric("EVA médio (dor)", k["eva_medio"], help="Escala visual analógica média (0-10)")
c4.metric("Risco de lesão", k["risco"], help="Pacientes com EVA ≥ 6")

st.divider()

# Distribuição de dor entre pacientes
pacientes = pacientes_da_empresa(user["company_id"])
faixas = {"Leve (0-3)": 0, "Moderada (4-6)": 0, "Alta (7-10)": 0}
for p in pacientes:
    hist = historico_fisio(p["patient_id"])
    if hist and hist[0]["escala_eva"] is not None:
        eva = hist[0]["escala_eva"]
        if eva <= 3:
            faixas["Leve (0-3)"] += 1
        elif eva <= 6:
            faixas["Moderada (4-6)"] += 1
        else:
            faixas["Alta (7-10)"] += 1

col1, col2 = st.columns(2)
with col1:
    st.subheader("Distribuição de dor (EVA)")
    if sum(faixas.values()) > 0:
        st.plotly_chart(pizza(list(faixas.keys()), list(faixas.values()), "Pacientes por nível de dor"),
                        use_container_width=True)
    else:
        st.info("Sem registros de dor ainda.")

with col2:
    st.subheader("Pacientes em atenção")
    em_risco = []
    for p in pacientes:
        hist = historico_fisio(p["patient_id"])
        if hist and hist[0]["escala_eva"] is not None and hist[0]["escala_eva"] >= 6:
            em_risco.append((p["nome"], hist[0]["escala_eva"]))
    if em_risco:
        for nome, eva in em_risco:
            st.markdown(f"⚠️ **{nome}** — EVA {eva}")
    else:
        st.success("Nenhum paciente com dor alta no momento.")
