"""Prescrições — fisioterapeuta monta uma ficha de treino para o paciente."""

import streamlit as st

st.set_page_config(page_title="Prescrições · MOVARA", page_icon="📋", layout="wide")

from services.session import require_role
from services.professional_service import pacientes_da_empresa, prescrever_treino
from components.sidebar import render_sidebar

user = require_role("fisioterapeuta")
render_sidebar()

st.title("📋 Prescrição de Treino")

pacientes = pacientes_da_empresa(user["company_id"])
if not pacientes:
    st.info("Nenhum paciente cadastrado.")
    st.stop()

GRUPOS = ["Peito", "Costas", "Pernas", "Ombro", "Braço", "Core", "Full body", "Reabilitação"]

# Estado da lista de exercícios em construção
if "presc_exercicios" not in st.session_state:
    st.session_state.presc_exercicios = []

nome_sel = st.selectbox("Paciente", [p["nome"] for p in pacientes])
p = next(x for x in pacientes if x["nome"] == nome_sel)

c1, c2 = st.columns(2)
nome_treino = c1.text_input("Nome do treino", value="Ficha A")
grupo = c2.selectbox("Grupo muscular / foco", GRUPOS)

st.subheader("Adicionar exercícios")
with st.form("add_ex", clear_on_submit=True):
    cols = st.columns([3, 1, 1, 1, 1])
    ex_nome = cols[0].text_input("Exercício")
    series = cols[1].number_input("Séries", 1, 10, 3)
    reps = cols[2].text_input("Reps", value="12")
    descanso = cols[3].number_input("Desc.(s)", 0, 300, 60)
    carga = cols[4].number_input("Carga(kg)", 0.0, 500.0, 0.0)
    obs = st.text_input("Observação do exercício")
    if st.form_submit_button("➕ Adicionar à ficha"):
        if ex_nome.strip():
            st.session_state.presc_exercicios.append({
                "nome": ex_nome.strip(), "series": series, "repeticoes": reps,
                "descanso_seg": descanso, "carga_kg": carga, "observacao": obs,
            })

# Lista atual
if st.session_state.presc_exercicios:
    st.subheader("Exercícios na ficha")
    for i, ex in enumerate(st.session_state.presc_exercicios):
        col1, col2 = st.columns([5, 1])
        col1.markdown(f"**{ex['nome']}** — {ex['series']}x{ex['repeticoes']} · {ex['carga_kg']}kg · {ex['descanso_seg']}s")
        if col2.button("Remover", key=f"rm{i}"):
            st.session_state.presc_exercicios.pop(i)
            st.rerun()

    obs_geral = st.text_area("Observações gerais da ficha")
    if st.button("💾 Salvar prescrição", type="primary"):
        prescrever_treino(p["patient_id"], user["company_id"], user["id"],
                          nome_treino, grupo, st.session_state.presc_exercicios, obs_geral)
        st.session_state.presc_exercicios = []
        st.success(f"Ficha '{nome_treino}' prescrita para {p['nome']}!")
        st.rerun()
else:
    st.caption("Adicione exercícios para montar a ficha.")
