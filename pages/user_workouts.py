"""Treinos do paciente — fichas, exercícios e progressão de carga."""

import streamlit as st

st.set_page_config(page_title="Treinos · MOVARA", page_icon="🏋️", layout="wide")

from services.session import require_role
from services.patient_service import (
    get_patient_by_user, listar_workouts, nomes_exercicios,
    progressao_carga, frequencia_semanal,
)
from components.sidebar import render_sidebar
from components.charts import linha_evolucao, barras_frequencia

user = require_role("paciente")
render_sidebar()

st.title("🏋️ Treinos")

p = get_patient_by_user(user["id"])
workouts = listar_workouts(p["id"])

tab_fichas, tab_progressao, tab_freq = st.tabs(["📋 Minhas fichas", "📈 Progressão de carga", "📊 Frequência"])

with tab_fichas:
    if not workouts:
        st.info("Nenhum treino prescrito ainda.")
    for w in workouts:
        status = "✅ Concluído" if w["concluido"] else "⏳ Pendente"
        data_str = w["data"].strftime("%d/%m/%Y") if w["data"] else ""
        with st.expander(f"{w['nome']} · {w['grupo_muscular']} · {data_str} — {status}"):
            for e in w["exercicios"]:
                st.markdown(f"**{e['nome']}**")
                st.caption(
                    f"{e['series']}x{e['repeticoes']} · "
                    f"carga {e['carga_kg']:.1f}kg · descanso {e['descanso_seg']}s"
                )
                if e["video_url"]:
                    st.caption(f"🎥 {e['video_url']}")
                if e["observacao"]:
                    st.caption(f"📝 {e['observacao']}")
                st.divider()

with tab_progressao:
    nomes = nomes_exercicios(p["id"])
    if not nomes:
        st.info("Sem exercícios registrados.")
    else:
        ex = st.selectbox("Escolha o exercício", nomes)
        hist = progressao_carga(p["id"], ex)
        if len(hist) >= 1:
            datas = [h["data"] for h in hist]
            cargas = [h["carga_kg"] for h in hist]
            st.plotly_chart(linha_evolucao(datas, cargas, f"Carga — {ex}", "kg"),
                            use_container_width=True)
            if len(cargas) >= 2:
                ganho = cargas[-1] - cargas[0]
                st.caption(f"Evolução de carga: **{ganho:+.1f} kg** desde o início.")

with tab_freq:
    freq = frequencia_semanal(p["id"], semanas=8)
    labels = [d.strftime("%d/%m") for d, _ in freq]
    valores = [v for _, v in freq]
    st.plotly_chart(barras_frequencia(labels, valores, "Treinos concluídos por semana"),
                    use_container_width=True)
    total = sum(valores)
    st.caption(f"Total de treinos concluídos nas últimas 8 semanas: **{total}**")
