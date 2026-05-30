"""
Serviço de upload. Salva o binário em /uploads/<company_id>/<patient_id>/
e registra os metadados no banco. Aceita PDF, JPG, JPEG, PNG.
"""

import os
import uuid
from database import get_session
import models as m

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_DIR = os.path.join(_BASE, "uploads")
EXTENSOES_OK = {"pdf", "jpg", "jpeg", "png"}


def salvar_upload(patient_id, company_id, categoria, arquivo):
    """arquivo: objeto retornado por st.file_uploader (tem .name, .type, .getbuffer())."""
    ext = arquivo.name.rsplit(".", 1)[-1].lower() if "." in arquivo.name else ""
    if ext not in EXTENSOES_OK:
        raise ValueError(f"Formato .{ext} não permitido. Use PDF, JPG, JPEG ou PNG.")

    pasta = os.path.join(UPLOAD_DIR, str(company_id), str(patient_id))
    os.makedirs(pasta, exist_ok=True)
    nome_unico = f"{uuid.uuid4().hex}.{ext}"
    caminho_abs = os.path.join(pasta, nome_unico)
    with open(caminho_abs, "wb") as f:
        f.write(arquivo.getbuffer())

    caminho_rel = os.path.relpath(caminho_abs, _BASE)
    with get_session() as db:
        db.add(m.Upload(patient_id=patient_id, company_id=company_id,
                       categoria=categoria, nome_arquivo=arquivo.name,
                       caminho=caminho_rel, mime=arquivo.type))


def listar_uploads(patient_id):
    with get_session() as db:
        rows = (db.query(m.Upload)
                .filter(m.Upload.patient_id == patient_id)
                .order_by(m.Upload.created_at.desc()).all())
        return [{
            "id": u.id, "categoria": u.categoria, "nome_arquivo": u.nome_arquivo,
            "caminho": os.path.join(_BASE, u.caminho), "mime": u.mime,
            "created_at": u.created_at,
        } for u in rows]


def excluir_upload(upload_id):
    with get_session() as db:
        u = db.get(m.Upload, upload_id)
        if u:
            caminho_abs = os.path.join(_BASE, u.caminho)
            if os.path.exists(caminho_abs):
                try:
                    os.remove(caminho_abs)
                except OSError:
                    pass
            db.delete(u)
