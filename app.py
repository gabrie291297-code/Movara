"""
MOVARA — Plataforma de Saúde, Treino e Reabilitação.
Entrypoint: tela de login. Após autenticar, redireciona ao painel do papel.

Rodar:  streamlit run app.py
"""

import streamlit as st

st.set_page_config(page_title="MOVARA", page_icon="💪", layout="wide",
                   initial_sidebar_state="collapsed")

from database import init_db
from services.auth_service import autenticar
from services.session import set_usuario, get_usuario
from components.sidebar import render_sidebar

# Garante banco + dados demo na primeira execução
from seed import seed_if_empty
seed_if_empty()

# Página inicial de cada papel (para onde mandar após o login)
HOME = {
    "paciente": "pages/user_dashboard.py",
    "fisioterapeuta": "pages/physio_dashboard.py",
    "nutricionista": "pages/physio_dashboard.py",
    "medico": "pages/doctor_dashboard.py",
    "admin": "pages/admin_dashboard.py",
}

user = get_usuario()

# Já logado: mostra sidebar e oferece atalho ao painel
if user:
    render_sidebar()
    st.title("💪 MOVARA")
    st.success(f"Você está logado como **{user['nome']}**.")
    st.page_link(HOME.get(user["role"], "app.py"), label="Ir para o meu painel", icon="➡️")
    st.stop()

# ----------------------- Tela de login -----------------------
col = st.columns([1, 1.4, 1])[1]
with col:
    st.markdown("<h1 style='text-align:center'>💪 MOVARA</h1>", unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align:center;color:#64748b'>Saúde, treino, nutrição e reabilitação em um só lugar.</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    with st.form("login"):
        email = st.text_input("E-mail")
        senha = st.text_input("Senha", type="password")
        entrar = st.form_submit_button("Entrar", type="primary", use_container_width=True)
    if entrar:
        u = autenticar(email, senha)
        if u:
            set_usuario(u)
            st.rerun()
        else:
            st.error("E-mail ou senha inválidos.")

    st.page_link("pages/register.py", label="Criar conta", icon="📝")

    with st.expander("🔑 Contas de demonstração"):
        st.markdown("""
| Papel | E-mail | Senha |
|---|---|---|
| Admin | admin@movara.com | admin123 |
| Fisioterapeuta | fisio@movara.com | 123456 |
| Nutricionista | nutri@movara.com | 123456 |
| Médico | medico@movara.com | 123456 |
| Paciente | paciente1@movara.com | 123456 |
""")
