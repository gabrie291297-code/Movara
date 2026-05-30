"""Gestão de usuários — admin cria profissionais e gerencia contas."""

import streamlit as st

st.set_page_config(page_title="Usuários · MOVARA", page_icon="👥", layout="wide")

from services.session import require_role
from services.admin_service import listar_usuarios, criar_profissional, excluir_usuario, listar_empresas
from components.sidebar import render_sidebar

user = require_role("admin")
render_sidebar()

st.title("👥 Gestão de Usuários")

empresas = listar_empresas()
emp_map = {e["id"]: e["name"] for e in empresas}

with st.expander("➕ Cadastrar profissional", expanded=False):
    with st.form("novo_prof", clear_on_submit=True):
        c1, c2 = st.columns(2)
        nome = c1.text_input("Nome *")
        email = c2.text_input("E-mail *")
        c3, c4 = st.columns(2)
        senha = c3.text_input("Senha *", type="password")
        role = c4.selectbox("Papel", ["fisioterapeuta", "nutricionista", "medico"])
        c5, c6, c7 = st.columns(3)
        empresa_id = c5.selectbox("Empresa", list(emp_map.keys()), format_func=lambda i: emp_map[i])
        especialidade = c6.text_input("Especialidade")
        registro = c7.text_input("Registro (CREFITO/CRN/CRM)")
        if st.form_submit_button("Criar", type="primary"):
            if not nome or not email or not senha:
                st.error("Preencha nome, e-mail e senha.")
            else:
                try:
                    criar_profissional(nome, email, senha, role, empresa_id, especialidade, registro)
                    st.success(f"{role.title()} criado!")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))

st.divider()

# Filtro por empresa
filtro = st.selectbox("Filtrar por empresa", [0] + list(emp_map.keys()),
                      format_func=lambda i: "Todas" if i == 0 else emp_map[i])
usuarios = listar_usuarios(filtro or None)

st.caption(f"{len(usuarios)} usuário(s)")
for u in usuarios:
    with st.container(border=True):
        col1, col2, col3 = st.columns([3, 2, 1])
        col1.markdown(f"**{u['nome']}**")
        col1.caption(u["email"])
        col2.markdown(f"`{u['role']}`")
        col2.caption(u["empresa"])
        # Não deixa excluir o próprio admin logado
        if u["id"] != user["id"]:
            if col3.button("Excluir", key=f"del{u['id']}"):
                excluir_usuario(u["id"])
                st.rerun()
        else:
            col3.caption("(você)")
