"""
Gerência de sessão da MOVARA sobre o st.session_state.
Centraliza login/logout e o guard de páginas por papel (RBAC).
"""

import streamlit as st


def set_usuario(user: dict):
    st.session_state["usuario"] = user


def get_usuario():
    return st.session_state.get("usuario")


def logout():
    for k in ("usuario",):
        st.session_state.pop(k, None)


def require_login():
    """Interrompe a página se ninguém estiver logado."""
    user = get_usuario()
    if not user:
        st.warning("Faça login para acessar.", icon="🔒")
        st.page_link("app.py", label="Ir para o login", icon="➡️")
        st.stop()
    return user


def require_role(*roles):
    """Garante login E que o papel do usuário esteja entre os permitidos."""
    user = require_login()
    if user["role"] not in roles:
        st.error("Você não tem permissão para acessar este módulo.", icon="🚫")
        st.stop()
    return user
