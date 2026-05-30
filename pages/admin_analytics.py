"""Analytics global — métricas agregadas e faturamento por empresa."""

import streamlit as st
import pandas as pd

st.set_page_config(page_title="Analytics · MOVARA", page_icon="📊", layout="wide")

from services.session import require_role
from services.admin_service import metricas_globais, faturamento_por_empresa
from components.sidebar import render_sidebar
from components.charts import barras_frequencia

user = require_role("admin")
render_sidebar()

st.title("📊 Analytics Global")

mg = metricas_globais()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Pacientes", mg["pacientes"])
c2.metric("Profissionais", mg["profissionais"])
c3.metric("MRR", f"R$ {mg['mrr']:,.0f}")
c4.metric("ARR", f"R$ {mg['arr']:,.0f}")

st.divider()
st.subheader("Faturamento por empresa")
fat = faturamento_por_empresa()
if fat:
    df = pd.DataFrame(fat)
    st.plotly_chart(
        barras_frequencia(df["empresa"].tolist(), df["valor"].tolist(), "Receita mensal (R$)"),
        use_container_width=True,
    )
    st.dataframe(df.rename(columns={"empresa": "Empresa", "plano": "Plano", "valor": "R$/mês"}),
                 use_container_width=True, hide_index=True)

st.caption(f"Total: {mg['empresas']} empresas · {mg['usuarios']} usuários na plataforma.")
