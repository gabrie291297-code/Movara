"""
Serviço de autenticação da MOVARA.

- Hash de senha com bcrypt (cai para PBKDF2/hashlib se bcrypt indisponível).
- Login valida credenciais e devolve o usuário.
- A sessão é gerenciada pelo próprio Streamlit (st.session_state), que já é
  por-usuário e isolada — não há necessidade de JWT num app Streamlit, pois
  não existe um cliente externo consumindo uma API stateless. Mantemos a
  função emit_token/verify_token como camada simbólica caso você exponha uma
  API no futuro.
"""

import hashlib
import hmac
import os
import base64

try:
    import bcrypt
    _HAS_BCRYPT = True
except Exception:
    _HAS_BCRYPT = False

from database import get_session
import models as m


# ----------------------- Hashing de senha -----------------------

def hash_senha(senha: str) -> str:
    """Gera hash da senha. Prefixa o método para permitir verificação correta."""
    if _HAS_BCRYPT:
        return "bcrypt$" + bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()
    # Fallback PBKDF2-HMAC-SHA256
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", senha.encode(), salt, 200_000)
    return "pbkdf2$" + base64.b64encode(salt).decode() + "$" + base64.b64encode(dk).decode()


def verificar_senha(senha: str, hash_armazenado: str) -> bool:
    try:
        if hash_armazenado.startswith("bcrypt$") and _HAS_BCRYPT:
            return bcrypt.checkpw(senha.encode(), hash_armazenado[len("bcrypt$"):].encode())
        if hash_armazenado.startswith("pbkdf2$"):
            _, salt_b64, dk_b64 = hash_armazenado.split("$")
            salt = base64.b64decode(salt_b64)
            dk_alvo = base64.b64decode(dk_b64)
            dk = hashlib.pbkdf2_hmac("sha256", senha.encode(), salt, 200_000)
            return hmac.compare_digest(dk, dk_alvo)
    except Exception:
        return False
    return False


# ----------------------- Operações de conta -----------------------

def autenticar(email: str, senha: str):
    """Retorna dict com dados do usuário se as credenciais baterem, senão None."""
    with get_session() as db:
        user = db.query(m.User).filter(m.User.email == email.strip().lower()).first()
        if user and verificar_senha(senha, user.senha_hash):
            return {
                "id": user.id, "nome": user.nome, "email": user.email,
                "role": user.role, "company_id": user.company_id,
            }
    return None


def email_existe(email: str) -> bool:
    with get_session() as db:
        return db.query(m.User).filter(m.User.email == email.strip().lower()).first() is not None


def registrar_usuario(nome, email, senha, role, company_id, extra=None):
    """Cria um User e, conforme o role, o perfil Patient ou Professional."""
    email = email.strip().lower()
    if email_existe(email):
        raise ValueError("E-mail já cadastrado.")
    extra = extra or {}
    with get_session() as db:
        user = m.User(company_id=company_id, nome=nome.strip(), email=email,
                      senha_hash=hash_senha(senha), role=role)
        db.add(user)
        db.flush()
        if role == "paciente":
            db.add(m.Patient(user_id=user.id, company_id=company_id,
                             altura_cm=extra.get("altura_cm"),
                             peso_kg=extra.get("peso_kg"),
                             objetivo=extra.get("objetivo")))
        elif role in ("fisioterapeuta", "nutricionista", "medico"):
            db.add(m.Professional(user_id=user.id, company_id=company_id,
                                  especialidade=extra.get("especialidade", role.title()),
                                  registro=extra.get("registro")))
        return user.id
