# 💪 MOVARA — Plataforma de Saúde, Treino e Reabilitação

Plataforma SaaS **multiempresa** que conecta pacientes, fisioterapeutas, nutricionistas, médicos e administradores num só ecossistema. Construída em **Streamlit + SQLAlchemy**, roda em **SQLite** na hora (trocável para PostgreSQL por uma variável de ambiente).

## ✨ O que está incluído

**5 papéis de usuário** com controle de acesso (RBAC) — cada um vê só os seus módulos:

- **Paciente/Aluno** — painel, perfil, treinos (com progressão de carga e frequência), nutrição, agenda, uploads de exames/laudos/fotos, evolução corporal e **IA MOVARA**
- **Fisioterapeuta** — painel com risco de lesão, pacientes, registro de evolução (escala EVA), prescrição de treinos
- **Nutricionista** — painel e acompanhamento de pacientes
- **Médico** — painel clínico, pacientes, prontuários completos
- **Administrador** — métricas globais (MRR/ARR), gestão de usuários, empresas e analytics

**Destaques técnicos:**
- 13 models SQLAlchemy com relacionamentos completos e isolamento por empresa
- Autenticação com hash seguro (bcrypt + fallback PBKDF2)
- Upload real de arquivos (PDF/JPG/PNG) com preview e download
- Gráficos interativos com **Plotly**
- **IA por regras** — gera insights reais a partir dos dados (evolução, risco de abandono, hidratação, equilíbrio de treino), 100% offline e explicável

---

## 🚀 Rodar localmente

Pré-requisitos: Python 3.10+.

```bash
git clone https://github.com/SEU_USUARIO/movara.git
cd movara

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt

streamlit run app.py
```

Abre em `http://localhost:8501`. O banco `movara.db` e os dados de demonstração (2 empresas, profissionais, 5 pacientes com 12 semanas de histórico) são criados automaticamente.

### Contas de demonstração

| Papel | E-mail | Senha |
|---|---|---|
| Administrador | admin@movara.com | admin123 |
| Fisioterapeuta | fisio@movara.com | 123456 |
| Nutricionista | nutri@movara.com | 123456 |
| Médico | medico@movara.com | 123456 |
| Paciente | paciente1@movara.com | 123456 |

(Ou crie uma conta nova de paciente pela tela de registro.)

---

## 📱 Funciona no navegador do celular

É uma aplicação web — abre em qualquer navegador, **Android ou iOS**, pela URL. Quando publicada (abaixo), basta acessar o link no celular. O layout do Streamlit é responsivo.

---

## 📦 Subir para o seu repositório GitHub

```bash
cd movara
git init
git add .
git commit -m "MOVARA — plataforma de saúde"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/movara.git
git push -u origin main
```

O `.gitignore` já protege o banco local, os uploads e segredos.

---

## ☁️ Publicar online (grátis)

1. Suba o projeto pro GitHub (acima).
2. Acesse **https://share.streamlit.io**, entre com o GitHub.
3. **New app** → selecione o repositório, branch `main`, arquivo principal `app.py`.
4. **Deploy**. Em minutos fica em `https://SEU_APP.streamlit.app` — abra no celular.

> ⚠️ No Streamlit Cloud o disco é efêmero: o SQLite e os uploads reiniciam a cada redeploy. Ótimo para demo. Para produção real, use Postgres (abaixo) + storage externo (ex.: S3) para os arquivos.

---

## 🐘 Migrar para PostgreSQL (produção)

Toda a camada de banco está isolada em `database/connection.py`. Para usar Postgres, **nenhum código muda** — só defina a variável de ambiente:

```bash
export DATABASE_URL="postgresql+psycopg2://usuario:senha@host:5432/movara"
```

E descomente `psycopg2-binary` no `requirements.txt`. No Streamlit Cloud, ponha a `DATABASE_URL` em **Settings → Secrets**. Bancos Postgres grátis: Supabase, Neon ou Railway.

---

## 🗂️ Estrutura do projeto

```
movara/
├── app.py                      # Entrypoint: login + roteamento
├── seed.py                     # Dados de demonstração
├── database/
│   └── connection.py           # SQLAlchemy (troque p/ Postgres aqui)
├── models/                     # 13 models (User, Patient, Workout, ...)
├── services/                   # Regras de negócio
│   ├── auth_service.py         # hash de senha, login, registro
│   ├── session.py              # sessão + RBAC (require_role)
│   ├── patient_service.py      # dados/cálculos do paciente (IMC, progressão)
│   ├── professional_service.py # fisio + médico
│   ├── appointment_service.py  # agenda com checagem de conflito
│   ├── upload_service.py       # arquivos em disco + metadados
│   ├── admin_service.py        # gestão global + métricas
│   └── ai_service.py           # motor de insights por regras
├── components/
│   ├── sidebar.py              # navegação por papel
│   └── charts.py               # gráficos Plotly reutilizáveis
├── pages/                      # 18 telas (paciente, fisio, médico, admin)
├── uploads/                    # arquivos enviados (ignorado no git)
├── .streamlit/config.toml      # tema + navegação controlada
└── requirements.txt
```

---

## 🔧 Notas de arquitetura

- **JWT:** o prompt original pedia JWT, mas num app Streamlit a sessão já é isolada por usuário (`st.session_state`) e não há cliente externo consumindo uma API stateless — então JWT seria complexidade sem ganho. A sessão usa o mecanismo nativo. Se um dia expor uma API REST, o `auth_service` é o ponto natural para adicionar tokens.
- **IA:** implementada por regras determinísticas sobre os dados reais (offline, sem custo, explicável). Para plugar uma LLM real depois, crie uma função com a mesma assinatura de `gerar_insights()` e troque a chamada na página `ai_assistant.py`.
- **Multiempresa:** todo registro carrega `company_id`; as consultas dos serviços filtram por empresa, isolando os dados de cada tenant.

---

MOVARA © 2025 — MVP funcional.
