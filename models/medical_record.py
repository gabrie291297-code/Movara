"""
Models clínicos: MedicalRecord (prontuário médico) e
PhysiotherapyRecord (registro de fisioterapia com escala EVA).
"""

from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship
from datetime import date

from database import Base


class MedicalRecord(Base):
    __tablename__ = "medical_records"

    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    medico_id = Column(Integer, ForeignKey("users.id"))

    data = Column(Date, default=date.today)
    queixa = Column(String(400))
    historico = Column(String(800))
    diagnostico = Column(String(400))
    prescricao = Column(String(600))
    encaminhamento = Column(String(300))

    patient = relationship("Patient", back_populates="medical_records")


class PhysiotherapyRecord(Base):
    __tablename__ = "physiotherapy_records"

    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    fisio_id = Column(Integer, ForeignKey("users.id"))

    data = Column(Date, default=date.today)
    diagnostico_funcional = Column(String(400))
    escala_eva = Column(Integer)          # dor 0-10
    mobilidade = Column(String(200))
    exercicios_prescritos = Column(String(600))
    evolucao = Column(String(600))

    patient = relationship("Patient", back_populates="physio_records")
