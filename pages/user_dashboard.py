"""Painel do paciente — visão geral com KPIs e gráfico de evolução de peso."""

import streamlit as st

st.set_page_config(page_title="Meu Painel · MOVARA", page_icon="🏠", layout="wide")

from services.session import require_role
from services.patient_service import (
    get_patient_by_user, listar_body_logs, listar_workouts,
    listar_appointments, imc, classificacao_imc,
)
from components.sidebar import render_sidebar
from components.charts import linha_evolucao

user = require_role("paciente")
render_sidebar()

st.title("🏠 Meu Painel")

p = get_patient_by_user(user["id"])
if not p:
    st.warning("Perfil de paciente não encontrado.")
    st.stop()

logs = listar_body_logs(p["id"])
workouts = listar_workouts(p["id"])
appts = listar_appointments(p["id"])

# KPIs
peso = p["peso_kg"]
gordura = p["percentual_gordura"]
imc_val = imc(peso, p["altura_cm"])
treinos_concluidos = sum(1 for w in workouts if w["concluido"])
proximas = [a for a in appts if a["status"] in ("Agendado", "Confirmado")]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Peso atual", f"{peso:.1f} kg" if peso else "—")
c2.metric("% Gordura", f"{gordura:.1f}%" if gordura else "—")
c3.metric("IMC", f"{imc_val}" if imc_val else "—", help=classificacao_imc(imc_val))
c4.metric("Treinos feitos", treinos_concluidos)

st.caption(f"🎯 Objetivo: **{p['objetivo'] or 'não definido'}**")
st.divider()

g1, g2 = st.columns([3, 2])
with g1:
    st.subheader("Evolução de peso")
    if logs:
        datas = [l["data"] for l in logs if l["peso_kg"]]
        pesos = [l["peso_kg"] for l in logs if l["peso_kg"]]
        if pesos:
            st.plotly_chart(linha_evolucao(datas, pesos, "Peso (kg)", "kg"),
                            use_container_width=True)
            delta = pesos[-1] - pesos[0]
            st.caption(f"Variação no período: **{delta:+.1f} kg**")
    else:
        st.info("Registre sua evolução na aba **Evolução** para ver gráficos aqui.")

with g2:
    st.subheader("Próximos agendamentos")
    if proximas:
        for a in proximas[:5]:
            quando = a["inicio"].strftime("%d/%m %H:%M") if a["inicio"] else "—"
            st.markdown(f"📅 **{a['tipo']}** — {quando}")
            st.caption(a["status"])
    else:
        st.caption("Sem agendamentos futuros.")
