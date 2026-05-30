"""
Agenda — comporta-se conforme o papel:
- Paciente: agenda e cancela seus próprios horários.
- Profissional: vê e gerencia os agendamentos onde é o profissional.
"""

import streamlit as st
from datetime import datetime, date, time, timedelta

st.set_page_config(page_title="Agenda · MOVARA", page_icon="📅", layout="wide")

from services.session import require_login
from services.patient_service import get_patient_by_user, listar_appointments
from services.appointment_service import (
    criar_agendamento, cancelar, atualizar_status,
    profissionais_da_empresa, agenda_do_profissional,
)
import models as m
from components.sidebar import render_sidebar

user = require_login()
render_sidebar()

st.title("📅 Agenda")

# ---------------- Visão do paciente ----------------
if user["role"] == "paciente":
    p = get_patient_by_user(user["id"])

    with st.expander("➕ Novo agendamento", expanded=True):
        profs = profissionais_da_empresa(user["company_id"])
        with st.form("novo_agend", clear_on_submit=True):
            tipo = st.selectbox("Tipo", m.TIPOS_AGENDAMENTO)
            prof_opt = {0: "Sem preferência"}
            prof_opt.update({pr["id"]: f"{pr['nome']} ({pr['especialidade']})" for pr in profs})
            prof_id = st.selectbox("Profissional", list(prof_opt.keys()),
                                   format_func=lambda i: prof_opt[i])
            c1, c2 = st.columns(2)
            dia = c1.date_input("Data", min_value=date.today())
            hora = c2.time_input("Horário", value=time(9, 0))
            obs = st.text_input("Observação")
            if st.form_submit_button("Agendar", type="primary"):
                inicio = datetime.combine(dia, hora)
                try:
                    criar_agendamento(p["id"], user["company_id"],
                                      prof_id or None, tipo, inicio, obs)
                    st.success("Agendamento criado!")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))

    st.subheader("Meus agendamentos")
    appts = listar_appointments(p["id"])
    futuros = [a for a in appts if a["inicio"] and a["inicio"] >= datetime.now()]
    passados = [a for a in appts if a["inicio"] and a["inicio"] < datetime.now()]

    st.caption("Próximos")
    if not futuros:
        st.info("Nenhum agendamento futuro.")
    for a in futuros:
        with st.container(border=True):
            col1, col2 = st.columns([4, 1])
            col1.markdown(f"**{a['tipo']}** — {a['inicio'].strftime('%d/%m/%Y %H:%M')}")
            col1.caption(f"{a['status']} · {a['observacao'] or ''}")
            if a["status"] != "Cancelado" and col2.button("Cancelar", key=f"c{a['id']}"):
                cancelar(a["id"])
                st.rerun()

    if passados:
        with st.expander("Histórico"):
            for a in passados:
                st.caption(f"{a['inicio'].strftime('%d/%m/%Y')} · {a['tipo']} · {a['status']}")

# ---------------- Visão do profissional ----------------
else:
    st.subheader("Minha agenda")
    agenda = agenda_do_profissional(user["id"])
    if not agenda:
        st.info("Sem agendamentos.")
    for a in agenda:
        with st.container(border=True):
            col1, col2 = st.columns([4, 1])
            quando = a["inicio"].strftime("%d/%m/%Y %H:%M") if a["inicio"] else "—"
            col1.markdown(f"**{a['tipo']}** — {a['paciente']}")
            col1.caption(f"{quando} · {a['status']}")
            novo = col2.selectbox("Status", m.STATUS_AGENDAMENTO,
                                  index=m.STATUS_AGENDAMENTO.index(a["status"]) if a["status"] in m.STATUS_AGENDAMENTO else 0,
                                  key=f"s{a['id']}", label_visibility="collapsed")
            if novo != a["status"]:
                atualizar_status(a["id"], novo)
                st.rerun()
