"""
Tela de registro. Cria conta de paciente (auto-serviço) escolhendo a empresa.
Profissionais e admins normalmente são criados pelo Admin (módulo admin_users),
mas a tela permite paciente se cadastrar sozinho.
"""

import streamlit as st

st.set_page_config(page_title="Criar conta · MOVARA", page_icon="📝", layout="centered")

from services.auth_service import registrar_usuario
from database import get_session
import models as m

st.title("📝 Criar conta")
st.caption("Cadastro de paciente / aluno")

# Lista de empresas para o paciente escolher onde se vincular
with get_session() as db:
    empresas = [(c.id, f"{c.name} ({c.tipo})") for c in db.query(m.Company).filter(m.Company.ativo == True).all()]

if not empresas:
    st.warning("Nenhuma empresa cadastrada ainda. Peça ao administrador para criar uma.")
    st.page_link("app.py", label="Voltar ao login", icon="↩️")
    st.stop()

with st.form("registro"):
    nome = st.text_input("Nome completo *")
    email = st.text_input("E-mail *")
    col1, col2 = st.columns(2)
    senha = col1.text_input("Senha *", type="password")
    senha2 = col2.text_input("Confirmar senha *", type="password")
    empresa_id = st.selectbox("Empresa / unidade *", options=[e[0] for e in empresas],
                              format_func=lambda i: dict(empresas)[i])
    st.markdown("**Dados iniciais (opcional)**")
    c1, c2, c3 = st.columns(3)
    altura = c1.number_input("Altura (cm)", 0, 250, 0)
    peso = c2.number_input("Peso (kg)", 0.0, 400.0, 0.0)
    objetivo = c3.selectbox("Objetivo", ["", "Hipertrofia", "Emagrecimento", "Reabilitação", "Condicionamento"])
    enviar = st.form_submit_button("Criar conta", type="primary", use_container_width=True)

if enviar:
    if not nome.strip() or not email.strip() or not senha:
        st.error("Preencha nome, e-mail e senha.")
    elif senha != senha2:
        st.error("As senhas não coincidem.")
    elif len(senha) < 6:
        st.error("A senha deve ter ao menos 6 caracteres.")
    else:
        try:
            registrar_usuario(
                nome, email, senha, role="paciente", company_id=empresa_id,
                extra={"altura_cm": altura or None, "peso_kg": peso or None,
                       "objetivo": objetivo or None},
            )
            st.success("Conta criada com sucesso! Volte ao login para entrar.")
            st.page_link("app.py", label="Ir para o login", icon="➡️")
        except ValueError as e:
            st.error(str(e))

st.divider()
st.page_link("app.py", label="Já tenho conta", icon="↩️")
