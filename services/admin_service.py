"""
Serviço do administrador. Diferente dos demais, o admin enxerga TODAS as
empresas (visão global da plataforma SaaS): usuários, empresas, planos,
faturamento e métricas agregadas.
"""

from database import get_session
from services.auth_service import hash_senha
import models as m


# ---------------- Empresas ----------------

def listar_empresas():
    with get_session() as db:
        rows = db.query(m.Company).all()
        out = []
        for c in rows:
            sub = c.subscription
            n_users = db.query(m.User).filter(m.User.company_id == c.id).count()
            n_pac = db.query(m.Patient).filter(m.Patient.company_id == c.id).count()
            out.append({
                "id": c.id, "name": c.name, "tipo": c.tipo, "ativo": c.ativo,
                "plano": sub.plano if sub else "—",
                "valor_mensal": sub.valor_mensal if sub else 0,
                "usuarios": n_users, "pacientes": n_pac,
            })
        return out


def criar_empresa(nome, tipo, plano, valor):
    with get_session() as db:
        c = m.Company(name=nome, tipo=tipo)
        db.add(c)
        db.flush()
        db.add(m.Subscription(company_id=c.id, plano=plano, valor_mensal=valor))


def alternar_empresa_ativa(company_id):
    with get_session() as db:
        c = db.get(m.Company, company_id)
        if c:
            c.ativo = not c.ativo


# ---------------- Usuários ----------------

def listar_usuarios(company_id=None):
    with get_session() as db:
        q = db.query(m.User, m.Company).join(m.Company, m.Company.id == m.User.company_id)
        if company_id:
            q = q.filter(m.User.company_id == company_id)
        rows = q.all()
        return [{
            "id": u.id, "nome": u.nome, "email": u.email, "role": u.role,
            "empresa": c.name, "company_id": u.company_id,
        } for u, c in rows]


def criar_profissional(nome, email, senha, role, company_id, especialidade, registro):
    from services.auth_service import registrar_usuario
    return registrar_usuario(nome, email, senha, role, company_id,
                             extra={"especialidade": especialidade, "registro": registro})


def excluir_usuario(user_id):
    with get_session() as db:
        u = db.get(m.User, user_id)
        if u:
            db.delete(u)


# ---------------- Métricas globais ----------------

def metricas_globais():
    with get_session() as db:
        empresas = db.query(m.Company).count()
        usuarios = db.query(m.User).count()
        pacientes = db.query(m.Patient).count()
        profissionais = db.query(m.Professional).count()
        # MRR = soma das assinaturas ativas
        subs = db.query(m.Subscription).filter(m.Subscription.ativo == True).all()
        mrr = sum(s.valor_mensal or 0 for s in subs)
        # contagem por papel
        from collections import Counter
        roles = Counter(u.role for u in db.query(m.User).all())
        # contagem por tipo de empresa
        tipos = Counter(c.tipo for c in db.query(m.Company).all())
        return {
            "empresas": empresas, "usuarios": usuarios, "pacientes": pacientes,
            "profissionais": profissionais, "mrr": mrr, "arr": mrr * 12,
            "roles": dict(roles), "tipos": dict(tipos),
        }


def faturamento_por_empresa():
    with get_session() as db:
        rows = (db.query(m.Company, m.Subscription)
                .join(m.Subscription, m.Subscription.company_id == m.Company.id).all())
        return [{"empresa": c.name, "plano": s.plano, "valor": s.valor_mensal or 0}
                for c, s in rows]
