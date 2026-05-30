"""
Model BodyLog — registros diários/periódicos do paciente:
peso, gordura, humor, sono, hidratação, dor. Alimenta os gráficos de evolução.
"""

from sqlalchemy import Column, Integer, Float, Date, String, ForeignKey
from sqlalchemy.orm import relationship
from datetime import date

from database import Base


class BodyLog(Base):
    __tablename__ = "body_logs"

    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)

    data = Column(Date, default=date.today)
    peso_kg = Column(Float)
    percentual_gordura = Column(Float)
    massa_muscular_kg = Column(Float)
    humor = Column(Integer)            # escala 1-5
    qualidade_sono = Column(Integer)   # escala 1-5
    hidratacao_litros = Column(Float)
    nivel_dor = Column(Integer)        # escala EVA 0-10
    observacao = Column(String(300))

    patient = relationship("Patient", back_populates="body_logs")
