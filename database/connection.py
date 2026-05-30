"""
MOVARA — Camada de conexão com o banco de dados.

Usa SQLAlchemy. Por padrão roda em SQLite local (zero configuração, funciona
na hora). Para migrar para PostgreSQL em produção, basta definir a variável de
ambiente DATABASE_URL — NENHUMA outra linha do projeto precisa mudar.

Exemplo Postgres:
    export DATABASE_URL="postgresql+psycopg2://usuario:senha@host:5432/movara"
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from contextlib import contextmanager

# Caminho do arquivo SQLite (raiz do projeto)
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SQLITE_PATH = os.path.join(_BASE_DIR, "movara.db")

# DATABASE_URL externa (Postgres) tem prioridade; senão, cai no SQLite local.
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{_SQLITE_PATH}")

# check_same_thread=False é necessário porque o Streamlit usa múltiplas threads.
# O argumento só se aplica ao SQLite; com Postgres ele é ignorado.
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=_connect_args, echo=False, future=True)

# Base declarativa compartilhada por todos os models.
Base = declarative_base()

# Fábrica de sessões.
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


@contextmanager
def get_session():
    """Context manager de sessão com commit/rollback automático.

    Uso:
        with get_session() as db:
            db.add(objeto)
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db():
    """Cria todas as tabelas (idempotente). Importa os models para registrá-los
    na metadata da Base antes de criar."""
    import models  # noqa: F401  (registra todos os models na Base.metadata)
    Base.metadata.create_all(bind=engine)
