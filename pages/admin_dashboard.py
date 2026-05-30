"""Painel do administrador — métricas globais da plataforma SaaS."""

import streamlit as st

st.set_page_config(page_title="Painel Admin · MOVARA", page_icon="🏠", layout="wide")

from services.session import require_role
from services.admin_service import metricas_globais
from components.sidebar import render_sidebar
from components.charts import pizza

user = require_role("admin")
render_sidebar()

st.title("🏠 Painel Administrativo")

mg = metricas_globais()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Empresas", mg["empresas"])
c2.metric("Usuários", mg["usuarios"])
c3.metric("MRR", f"R$ {mg['mrr']:,.0f}", help="Receita recorrente mensal")
c4.metric("ARR", f"R$ {mg['arr']:,.0f}", help="Receita recorrente anual")

st.divider()
col1, col2 = st.columns(2)
with col1:
    st.subheader("Usuários por papel")
    if mg["roles"]:
        st.plotly_chart(pizza(list(mg["roles"].keys()), list(mg["roles"].values()), "Distribuição de papéis"),
                        use_container_width=True)
with col2:
    st.subheader("Empresas por tipo")
    if mg["tipos"]:
        st.plotly_chart(pizza(list(mg["tipos"].keys()), list(mg["tipos"].values()), "Tipos de empresa"),
                        use_container_width=True)
