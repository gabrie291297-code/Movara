"""
Evolução do paciente — registro de dados corporais (peso, gordura, humor,
sono, hidratação, dor) e gráficos de evolução de tudo.
"""

import streamlit as st
from datetime import date

st.set_page_config(page_title="Evolução · MOVARA", page_icon="📈", layout="wide")

from services.session import require_role
from services.patient_service import get_patient_by_user, listar_body_logs, registrar_body_log
from components.sidebar import render_sidebar
from components.charts import linha_evolucao, multi_linha

user = require_role("paciente")
render_sidebar()

st.title("📈 Minha Evolução")

p = get_patient_by_user(user["id"])

with st.expander("➕ Registrar medição de hoje", expanded=False):
    with st.form("novo_log", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        peso = c1.number_input("Peso (kg)", 0.0, 400.0, 0.0, step=0.1)
        gordura = c2.number_input("% Gordura", 0.0, 70.0, 0.0, step=0.1)
        massa = c3.number_input("Massa muscular (kg)", 0.0, 150.0, 0.0, step=0.1)
        c4, c5, c6 = st.columns(3)
        humor = c4.slider("Humor", 1, 5, 3)
        sono = c5.slider("Qualidade do sono", 1, 5, 3)
        agua = c6.number_input("Hidratação (L)", 0.0, 10.0, 2.0, step=0.1)
        dor = st.slider("Nível de dor (EVA 0-10)", 0, 10, 0)
        if st.form_submit_button("Registrar", type="primary"):
            registrar_body_log(p["id"], user["company_id"], {
                "data": date.today(),
                "peso_kg": peso or None, "percentual_gordura": gordura or None,
                "massa_muscular_kg": massa or None, "humor": humor,
                "qualidade_sono": sono, "hidratacao_litros": agua, "nivel_dor": dor,
            })
            st.success("Medição registrada!")
            st.rerun()

logs = listar_body_logs(p["id"])
if not logs:
    st.info("Registre sua primeira medição acima para começar a acompanhar sua evolução.")
    st.stop()

# Composição corporal (peso + gordura + massa)
st.subheader("Composição corporal")
series = {}
peso_pts = [{"data": l["data"], "valor": l["peso_kg"]} for l in logs if l["peso_kg"]]
gord_pts = [{"data": l["data"], "valor": l["percentual_gordura"]} for l in logs if l["percentual_gordura"]]
massa_pts = [{"data": l["data"], "valor": l["massa_muscular_kg"]} for l in logs if l["massa_muscular_kg"]]
if peso_pts:
    series["Peso (kg)"] = peso_pts
if gord_pts:
    series["% Gordura"] = gord_pts
if massa_pts:
    series["Massa muscular (kg)"] = massa_pts
if series:
    st.plotly_chart(multi_linha(series, "Evolução corporal"), use_container_width=True)

# Bem-estar
st.subheader("Bem-estar")
col1, col2 = st.columns(2)
with col1:
    pts = [(l["data"], l["hidratacao_litros"]) for l in logs if l["hidratacao_litros"]]
    if pts:
        st.plotly_chart(
            linha_evolucao([d for d, _ in pts], [v for _, v in pts], "Hidratação (L)", "L", "#3b82f6"),
            use_container_width=True,
        )
with col2:
    pts = [(l["data"], l["nivel_dor"]) for l in logs if l["nivel_dor"] is not None]
    if pts:
        st.plotly_chart(
            linha_evolucao([d for d, _ in pts], [v for _, v in pts], "Nível de dor (EVA)", "", "#ef4444"),
            use_container_width=True,
        )

# Tabela
with st.expander("📋 Ver todos os registros"):
    import pandas as pd
    st.dataframe(pd.DataFrame(logs), use_container_width=True, hide_index=True)
