"""Perfil do paciente — edição de dados corporais e objetivo."""

import streamlit as st

st.set_page_config(page_title="Meu Perfil · MOVARA", page_icon="👤", layout="wide")

from services.session import require_role
from services.patient_service import get_patient_by_user, atualizar_perfil, imc, classificacao_imc
from components.sidebar import render_sidebar

user = require_role("paciente")
render_sidebar()

st.title("👤 Meu Perfil")

p = get_patient_by_user(user["id"])
if not p:
    st.warning("Perfil não encontrado.")
    st.stop()

OBJETIVOS = ["Hipertrofia", "Emagrecimento", "Reabilitação", "Condicionamento", "Saúde geral"]

with st.form("perfil"):
    st.subheader("Dados pessoais")
    c1, c2 = st.columns(2)
    sexo = c1.selectbox("Sexo", ["", "M", "F", "Outro"],
                        index=["", "M", "F", "Outro"].index(p["sexo"]) if p["sexo"] in ["M", "F", "Outro"] else 0)
    objetivo = c2.selectbox("Objetivo", OBJETIVOS,
                            index=OBJETIVOS.index(p["objetivo"]) if p["objetivo"] in OBJETIVOS else 0)

    st.subheader("Medidas")
    m1, m2, m3 = st.columns(3)
    altura = m1.number_input("Altura (cm)", 0, 250, int(p["altura_cm"]) if p["altura_cm"] else 0)
    peso = m2.number_input("Peso (kg)", 0.0, 400.0, float(p["peso_kg"]) if p["peso_kg"] else 0.0, step=0.1)
    gordura = m3.number_input("% Gordura", 0.0, 70.0, float(p["percentual_gordura"]) if p["percentual_gordura"] else 0.0, step=0.1)

    salvar = st.form_submit_button("Salvar alterações", type="primary")

if salvar:
    atualizar_perfil(p["id"], {
        "sexo": sexo or None, "objetivo": objetivo,
        "altura_cm": altura or None, "peso_kg": peso or None,
        "percentual_gordura": gordura or None,
    })
    st.success("Perfil atualizado!")
    st.rerun()

imc_val = imc(peso or p["peso_kg"], altura or p["altura_cm"])
if imc_val:
    st.divider()
    st.metric("IMC calculado", imc_val, help=classificacao_imc(imc_val))
    st.caption(f"Classificação: **{classificacao_imc(imc_val)}**")
