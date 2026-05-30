"""Gestão de empresas (tenants) — admin cria e gerencia empresas e planos."""

import streamlit as st

st.set_page_config(page_title="Empresas · MOVARA", page_icon="🏢", layout="wide")

from services.session import require_role
from services.admin_service import listar_empresas, criar_empresa, alternar_empresa_ativa
from components.sidebar import render_sidebar

user = require_role("admin")
render_sidebar()

st.title("🏢 Gestão de Empresas")

TIPOS = ["Academia", "Clínica", "Consultório", "Centro de Fisioterapia"]
PLANOS = {"Starter": 199, "Pro": 499, "Enterprise": 1299}

with st.expander("➕ Nova empresa", expanded=False):
    with st.form("nova_emp", clear_on_submit=True):
        c1, c2 = st.columns(2)
        nome = c1.text_input("Nome da empresa *")
        tipo = c2.selectbox("Tipo", TIPOS)
        c3, c4 = st.columns(2)
        plano = c3.selectbox("Plano", list(PLANOS.keys()))
        valor = c4.number_input("Valor mensal (R$)", 0.0, 99999.0, float(PLANOS["Starter"]))
        if st.form_submit_button("Criar empresa", type="primary"):
            if nome.strip():
                criar_empresa(nome.strip(), tipo, plano, valor)
                st.success("Empresa criada!")
                st.rerun()
            else:
                st.error("Informe o nome.")

st.divider()
empresas = listar_empresas()
st.caption(f"{len(empresas)} empresa(s)")
for e in empresas:
    with st.container(border=True):
        col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
        status = "🟢 Ativa" if e["ativo"] else "🔴 Inativa"
        col1.markdown(f"**{e['name']}**")
        col1.caption(f"{e['tipo']} · {status}")
        col2.markdown(f"Plano: **{e['plano']}**")
        col2.caption(f"R$ {e['valor_mensal']:,.0f}/mês")
        col3.markdown(f"👥 {e['usuarios']} usuários")
        col3.caption(f"🧑‍⚕️ {e['pacientes']} pacientes")
        if col4.button("Ativar/Inativar", key=f"t{e['id']}"):
            alternar_empresa_ativa(e["id"])
            st.rerun()
