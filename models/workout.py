"""
Models de treino: Workout (sessão/ficha) e Exercise (exercício dentro da ficha).

Registram exercício, séries, repetições, descanso, carga, vídeo demonstrativo
e observações do profissional. O histórico de Workouts permite acompanhar
progressão de carga e frequência.
"""

from sqlalchemy import Column, Integer, String, Date, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from datetime import date

from database import Base


class Workout(Base):
    __tablename__ = "workouts"

    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    criado_por = Column(Integer, ForeignKey("users.id"))   # profissional que prescreveu

    nome = Column(String(120), default="Treino")
    data = Column(Date, default=date.today)
    grupo_muscular = Column(String(80))   # Peito, Costas, Pernas, Ombro, Braço, Full body...
    concluido = Column(Boolean, default=False)
    observacoes = Column(String(400))

    patient = relationship("Patient", back_populates="workouts")
    exercises = relationship("Exercise", back_populates="workout", cascade="all, delete-orphan")


class Exercise(Base):
    __tablename__ = "exercises"

    id = Column(Integer, primary_key=True)
    workout_id = Column(Integer, ForeignKey("workouts.id"), nullable=False)

    nome = Column(String(120), nullable=False)
    series = Column(Integer, default=3)
    repeticoes = Column(String(40), default="12")   # texto p/ aceitar "8-12", "até a falha"
    descanso_seg = Column(Integer, default=60)
    carga_kg = Column(Float, default=0.0)
    video_url = Column(String(300))
    observacao = Column(String(300))

    workout = relationship("Workout", back_populates="exercises")
