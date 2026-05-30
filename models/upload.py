"""
Model Upload — arquivos enviados pelo paciente (exames, laudos, fotos,
receitas, documentos). Guarda metadados; o binário fica em /uploads.
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base

CATEGORIAS_UPLOAD = ["Exames", "Laudos", "Fotos", "Receitas", "Documentos"]


class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)

    categoria = Column(String(40), default="Documentos")
    nome_arquivo = Column(String(200))
    caminho = Column(String(400))     # caminho relativo em /uploads
    mime = Column(String(60))
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="uploads")
