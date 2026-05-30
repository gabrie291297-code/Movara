"""
Sidebar da MOVARA: mostra identidade do usuário e os links de navegação
permitidos para o seu papel (RBAC). Cada papel vê apenas seus módulos.
"""

import streamlit as st
from services.session import get_usuario, logout
from database import get_session
import models as m

ROLE_LABEL = {
    "paciente": "Paciente / Aluno",
    "fisioterapeuta": "Fisioterapeuta",
    "nutricionista": "Nutricionista",
    "medico": "Médico",
    "admin": "Administrador",
}

# Mapa de navegação por papel: (arquivo da página, rótulo, ícone)
NAV = {
    "paciente": [
        ("pages/user_dashboard.py", "Meu Painel", "🏠"),
        ("pages/user_profile.py", "Meu Perfil", "👤"),
        ("pages/user_workouts.py", "Treinos", "🏋️"),
        ("pages/user_nutrition.py", "Nutrição", "🥗"),
        ("pages/user_appointments.py", "Agenda", "📅"),
        ("pages/user_uploads.py", "Meus Arquivos", "📎"),
        ("pages/user_history.py", "Evolução", "📈"),
        ("pages/ai_assistant.py", "IA MOVARA", "🤖"),
    ],
    "fisioterapeuta": [
        ("pages/physio_dashboard.py", "Painel Fisio", "🏠"),
        ("pages/physio_patients.py", "Pacientes", "🧑‍⚕️"),
        ("pages/physio_prescriptions.py", "Prescrições", "📋"),
        ("pages/user_appointments.py", "Agenda", "📅"),
    ],
    "nutricionista": [
        ("pages/physio_dashboard.py", "Painel", "🏠"),
        ("pages/physio_patients.py", "Pacientes", "🧑‍⚕️"),
        ("pages/user_appointments.py", "Agenda", "📅"),
    ],
    "medico": [
        ("pages/doctor_dashboard.py", "Painel Médico", "🏠"),
        ("pages/doctor_patients.py", "Pacientes", "🧑‍⚕️"),
        ("pages/doctor_records.py", "Prontuários", "📋"),
        ("pages/user_appointments.py", "Agenda", "📅"),
    ],
    "admin": [
        ("pages/admin_dashboard.py", "Painel Admin", "🏠"),
        ("pages/admin_users.py", "Usuários", "👥"),
        ("pages/admin_companies.py", "Empresas", "🏢"),
        ("pages/admin_analytics.py", "Analytics", "📊"),
    ],
}


def render_sidebar():
    user = get_usuario()
    if not user:
        return
    with st.sidebar:
        st.markdown("## 💪 MOVARA")
        # Nome da empresa (tenant)
        with get_session() as db:
            comp = db.get(m.Company, user["company_id"])
            empresa = comp.name if comp else "—"
        st.caption(empresa)
        st.divider()
        st.markdown(f"**{user['nome']}**")
        st.caption(ROLE_LABEL.get(user["role"], user["role"]))
        st.divider()

        for arquivo, rotulo, icone in NAV.get(user["role"], []):
            st.page_link(arquivo, label=rotulo, icon=icone)

        st.divider()
        if st.button("Sair", use_container_width=True):
            logout()
            st.rerun()
