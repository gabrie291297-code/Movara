"""
Model Appointment — agendamentos: consulta médica, consulta nutricional,
sessão de fisioterapia, avaliação física.
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base

TIPOS_AGENDAMENTO = [
    "Consulta médica",
    "Consulta nutricional",
    "Sessão de fisioterapia",
    "Avaliação física",
]

STATUS_AGENDAMENTO = ["Agendado", "Confirmado", "Cancelado", "Concluído"]


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    profissional_id = Column(Integer, ForeignKey("users.id"))

    tipo = Column(String(60), nullable=False)
    inicio = Column(DateTime, nullable=False)
    fim = Column(DateTime)
    status = Column(String(20), default="Agendado")
    observacao = Column(String(300))
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="appointments")
