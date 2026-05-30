"""Pacientes do profissional — lista, detalhe e registro de evolução fisio."""

import streamlit as st

st.set_page_config(page_title="Pacientes · MOVARA", page_icon="🧑‍⚕️", layout="wide")

from services.session import require_role
from services.professional_service import (
    pacientes_da_empresa, registrar_fisio, historico_fisio,
)
from services.patient_service import listar_body_logs, imc, classificacao_imc
from components.sidebar import render_sidebar
from components.charts import linha_evolucao

user = require_role("fisioterapeuta", "nutricionista")
render_sidebar()

st.title("🧑‍⚕️ Pacientes")

pacientes = pacientes_da_empresa(user["company_id"])
if not pacientes:
    st.info("Nenhum paciente cadastrado na empresa.")
    st.stop()

nome_sel = st.selectbox("Selecione o paciente",
                        [p["nome"] for p in pacientes])
p = next(x for x in pacientes if x["nome"] == nome_sel)

c1, c2, c3 = st.columns(3)
c1.metric("Peso", f"{p['peso_kg']:.1f} kg" if p["peso_kg"] else "—")
imc_val = imc(p["peso_kg"], p["altura_cm"])
c2.metric("IMC", imc_val or "—", help=classificacao_imc(imc_val))
c3.metric("Objetivo", p["objetivo"] or "—")

tab_evo, tab_fisio = st.tabs(["📈 Evolução corporal", "📋 Registro de fisioterapia"])

with tab_evo:
    logs = listar_body_logs(p["patient_id"])
    pesos = [(l["data"], l["peso_kg"]) for l in logs if l["peso_kg"]]
    if pesos:
        st.plotly_chart(
            linha_evolucao([d for d, _ in pesos], [v for _, v in pesos], "Peso (kg)", "kg"),
            use_container_width=True,
        )
    else:
        st.caption("Paciente ainda não registrou medições.")

with tab_fisio:
    # Só fisioterapeuta registra ficha de fisio
    if user["role"] == "fisioterapeuta":
        with st.expander("➕ Novo registro de evolução"):
            with st.form("novo_fisio", clear_on_submit=True):
                diag = st.text_input("Diagnóstico funcional")
                eva = st.slider("Escala EVA (dor)", 0, 10, 3)
                mob = st.text_input("Mobilidade")
                ex = st.text_area("Exercícios prescritos")
                evo = st.text_area("Evolução")
                if st.form_submit_button("Salvar registro", type="primary"):
                    registrar_fisio(p["patient_id"], user["company_id"], user["id"], {
                        "diagnostico_funcional": diag, "escala_eva": eva,
                        "mobilidade": mob, "exercicios_prescritos": ex, "evolucao": evo,
                    })
                    st.success("Registro salvo!")
                    st.rerun()

    st.subheader("Histórico de fisioterapia")
    hist = historico_fisio(p["patient_id"])
    if not hist:
        st.caption("Sem registros de fisioterapia.")
    for r in hist:
        with st.container(border=True):
            st.markdown(f"**{r['data']}** · EVA {r['escala_eva']}")
            if r["diagnostico_funcional"]:
                st.caption(f"Diagnóstico: {r['diagnostico_funcional']}")
            if r["evolucao"]:
                st.write(r["evolucao"])
