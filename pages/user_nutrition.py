"""Nutrição do paciente — plano alimentar com upload de documento e cadastro manual."""

import streamlit as st

st.set_page_config(page_title="Nutrição · MOVARA", page_icon="🥗", layout="wide")

from datetime import date
from services.session import require_role
from services.patient_service import (
    get_patient_by_user, get_nutrition_plan, listar_body_logs,
    imc, classificacao_imc,
)
from services.upload_service import salvar_upload, listar_uploads
from database import get_session
import models as m
from components.sidebar import render_sidebar
from components.charts import linha_evolucao, gauge

user = require_role("paciente")
render_sidebar()

st.title("🥗 Nutrição")

p = get_patient_by_user(user["id"])
plano = get_nutrition_plan(p["id"])

# KPIs
c1, c2, c3 = st.columns(3)
imc_val = imc(p["peso_kg"], p["altura_cm"])
c1.metric("Peso atual", f"{p['peso_kg']:.1f} kg" if p["peso_kg"] else "—")
c2.metric("IMC", imc_val or "—", help=classificacao_imc(imc_val))
c3.metric("Meta calórica",
          f"{plano['calorias_alvo']} kcal" if plano and plano["calorias_alvo"] else "—")

st.divider()

tab_plano, tab_cadastrar, tab_upload, tab_graficos = st.tabs([
    "🍽️ Meu plano",
    "✏️ Cadastrar refeições",
    "📄 Documento do plano",
    "📊 Evolução",
])

# ── ABA 1: exibe o plano ativo ───────────────────────────────────────────────
with tab_plano:
    if not plano:
        st.info(
            "Você ainda não tem um plano alimentar cadastrado.\n\n"
            "Use a aba **✏️ Cadastrar refeições** para adicionar seu plano manualmente, "
            "ou envie o documento na aba **📄 Documento do plano**."
        )
    else:
        st.caption(
            f"**{plano['nome']}**"
            + (f" · Objetivo: {plano['objetivo']}" if plano["objetivo"] else "")
            + (f" · {plano['calorias_alvo']} kcal/dia" if plano["calorias_alvo"] else "")
        )
        for ref in plano["meals"]:
            with st.container(border=True):
                col_h, col_n = st.columns([1, 4])
                col_h.markdown(f"### 🕐 {ref['horario']}")
                col_n.markdown(f"**{ref['nome']}**")
                st.write(ref["descricao"])
                if ref["substituicoes"]:
                    st.caption(f"🔄 **Substituições:** {ref['substituicoes']}")

# ── ABA 2: cadastro manual do plano ─────────────────────────────────────────
with tab_cadastrar:
    st.subheader("✏️ Cadastrar plano alimentar")
    st.caption("Preencha os dados do seu plano. Você pode adicionar quantas refeições quiser.")

    # Inicializa a lista de refeições em construção no session_state
    if "refeicoes_temp" not in st.session_state:
        st.session_state.refeicoes_temp = []

    # Dados gerais do plano
    with st.form("dados_plano", clear_on_submit=False):
        c1, c2, c3 = st.columns(3)
        nome_plano = c1.text_input("Nome do plano", value="Plano Alimentar")
        objetivo_plano = c2.text_input("Objetivo", placeholder="ex: emagrecimento")
        calorias = c3.number_input("Meta calórica (kcal)", 0, 9999, 0)
        st.form_submit_button("💾 Salvar dados gerais", disabled=True)

    st.divider()
    st.markdown("**Adicionar refeição**")

    with st.form("add_refeicao", clear_on_submit=True):
        c1, c2 = st.columns([1, 3])
        horario = c1.text_input("Horário", placeholder="07:30")
        nome_ref = c2.text_input("Nome da refeição", placeholder="Café da manhã")
        descricao = st.text_area("Alimentos e quantidades",
                                 placeholder="2 ovos mexidos, 2 fatias de pão integral, 1 banana...")
        substituicoes = st.text_input("Substituições (opcional)",
                                      placeholder="Tapioca com queijo no lugar do pão")
        if st.form_submit_button("➕ Adicionar refeição"):
            if nome_ref.strip() and descricao.strip():
                st.session_state.refeicoes_temp.append({
                    "horario": horario.strip(),
                    "nome": nome_ref.strip(),
                    "descricao": descricao.strip(),
                    "substituicoes": substituicoes.strip(),
                })
                st.success(f"Refeição '{nome_ref}' adicionada!")
            else:
                st.error("Preencha ao menos o nome e a descrição da refeição.")

    # Lista as refeições adicionadas até agora
    if st.session_state.refeicoes_temp:
        st.markdown(f"**{len(st.session_state.refeicoes_temp)} refeição(ões) na lista:**")
        for i, ref in enumerate(st.session_state.refeicoes_temp):
            with st.container(border=True):
                col1, col2 = st.columns([5, 1])
                col1.markdown(f"🕐 **{ref['horario']} — {ref['nome']}**")
                col1.caption(ref["descricao"][:100] + ("..." if len(ref["descricao"]) > 100 else ""))
                if ref["substituicoes"]:
                    col1.caption(f"🔄 {ref['substituicoes']}")
                if col2.button("Remover", key=f"rm_{i}"):
                    st.session_state.refeicoes_temp.pop(i)
                    st.rerun()

        st.divider()
        col_salvar, col_limpar = st.columns(2)

        if col_salvar.button("✅ Salvar plano completo", type="primary", use_container_width=True):
            with get_session() as db:
                np = m.NutritionPlan(
                    patient_id=p["id"],
                    company_id=user["company_id"],
                    nome=nome_plano or "Plano Alimentar",
                    objetivo=objetivo_plano or None,
                    calorias_alvo=calorias or None,
                    data=date.today(),
                )
                db.add(np)
                db.flush()
                for ref in st.session_state.refeicoes_temp:
                    db.add(m.Meal(
                        plan_id=np.id,
                        horario=ref["horario"],
                        nome=ref["nome"],
                        descricao=ref["descricao"],
                        substituicoes=ref["substituicoes"],
                    ))
            st.session_state.refeicoes_temp = []
            st.success("Plano salvo! Veja na aba **🍽️ Meu plano**.")
            st.rerun()

        if col_limpar.button("🗑️ Limpar lista", use_container_width=True):
            st.session_state.refeicoes_temp = []
            st.rerun()
    else:
        st.caption("Nenhuma refeição adicionada ainda. Use o formulário acima.")

# ── ABA 3: upload do documento ───────────────────────────────────────────────
with tab_upload:
    st.subheader("📄 Documento do plano alimentar")
    st.caption(
        "Envie o PDF ou foto do plano prescrito pelo nutricionista para "
        "ter o documento guardado. Depois cadastre as refeições na aba **✏️ Cadastrar refeições**."
    )

    arquivo = st.file_uploader(
        "Selecione o arquivo (PDF, JPG, PNG)",
        type=["pdf", "jpg", "jpeg", "png"],
    )

    if arquivo:
        # Preview se for imagem
        if arquivo.type and arquivo.type.startswith("image"):
            st.image(arquivo, caption="Preview do documento", width=500)

        if st.button("⬆️ Salvar documento", type="primary"):
            try:
                arquivo.seek(0)
                salvar_upload(p["id"], user["company_id"], "Receitas", arquivo)
                st.success(f"Documento '{arquivo.name}' salvo com sucesso!")
                st.rerun()
            except ValueError as e:
                st.error(str(e))

    # Lista documentos já enviados
    uploads = [u for u in listar_uploads(p["id"]) if u["categoria"] == "Receitas"]
    if uploads:
        st.divider()
        st.markdown(f"**{len(uploads)} documento(s) salvo(s):**")
        for u in uploads:
            with st.container(border=True):
                import os
                col1, col2 = st.columns([4, 1])
                col1.markdown(f"📄 **{u['nome_arquivo']}**")
                col1.caption(u["created_at"].strftime("%d/%m/%Y %H:%M") if u["created_at"] else "")
                if os.path.exists(u["caminho"]):
                    with open(u["caminho"], "rb") as f:
                        col2.download_button(
                            "Baixar", f.read(),
                            file_name=u["nome_arquivo"],
                            key=f"dl_{u['id']}",
                        )

# ── ABA 4: gráficos ─────────────────────────────────────────────────────────
with tab_graficos:
    logs = listar_body_logs(p["id"])
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Evolução de peso")
        pesos = [(l["data"], l["peso_kg"]) for l in logs if l["peso_kg"]]
        if pesos:
            st.plotly_chart(
                linha_evolucao([d for d, _ in pesos], [v for _, v in pesos], "Peso (kg)", "kg"),
                use_container_width=True,
            )
        else:
            st.caption("Registre medições na aba Evolução para ver o gráfico.")
    with col2:
        st.subheader("Aderência hídrica")
        hidr = [l["hidratacao_litros"] for l in logs if l["hidratacao_litros"]]
        if hidr:
            media = sum(hidr) / len(hidr)
            aderencia = min(100, round(100 * media / 2.5))
            st.plotly_chart(gauge(aderencia, "Aderência hídrica (%)"), use_container_width=True)
            st.caption(f"Média diária: **{media:.1f} L** (meta: 2,5 L)")
        else:
            st.caption("Registre hidratação na aba Evolução para ver o gauge.")
            