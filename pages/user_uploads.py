"""Uploads do paciente — envio e gestão de exames, laudos, fotos, receitas."""

import streamlit as st
import os

st.set_page_config(page_title="Meus Arquivos · MOVARA", page_icon="📎", layout="wide")

from services.session import require_role
from services.patient_service import get_patient_by_user
from services.upload_service import salvar_upload, listar_uploads, excluir_upload
import models as m
from components.sidebar import render_sidebar

user = require_role("paciente")
render_sidebar()

st.title("📎 Meus Arquivos")

p = get_patient_by_user(user["id"])

with st.expander("⬆️ Enviar novo arquivo", expanded=True):
    categoria = st.selectbox("Categoria", m.CATEGORIAS_UPLOAD)
    arquivo = st.file_uploader("Selecione o arquivo (PDF, JPG, JPEG, PNG)",
                               type=["pdf", "jpg", "jpeg", "png"])
    if arquivo and st.button("Enviar", type="primary"):
        try:
            salvar_upload(p["id"], user["company_id"], categoria, arquivo)
            st.success(f"'{arquivo.name}' enviado em {categoria}!")
            st.rerun()
        except ValueError as e:
            st.error(str(e))

st.divider()

uploads = listar_uploads(p["id"])
if not uploads:
    st.info("Você ainda não enviou arquivos.")
else:
    # Agrupa por categoria
    for cat in m.CATEGORIAS_UPLOAD:
        itens = [u for u in uploads if u["categoria"] == cat]
        if not itens:
            continue
        st.subheader(f"{cat} ({len(itens)})")
        for u in itens:
            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 1, 1])
                col1.markdown(f"📄 **{u['nome_arquivo']}**")
                col1.caption(u["created_at"].strftime("%d/%m/%Y %H:%M") if u["created_at"] else "")
                # Preview de imagem
                if u["mime"] and u["mime"].startswith("image") and os.path.exists(u["caminho"]):
                    with st.expander("Ver imagem"):
                        st.image(u["caminho"], width=300)
                # Download
                if os.path.exists(u["caminho"]):
                    with open(u["caminho"], "rb") as f:
                        col2.download_button("Baixar", f.read(), file_name=u["nome_arquivo"],
                                             key=f"dl{u['id']}")
                if col3.button("Excluir", key=f"del{u['id']}"):
                    excluir_upload(u["id"])
                    st.rerun()
