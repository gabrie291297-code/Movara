"""
Models de nutrição: NutritionPlan (plano alimentar) e Meal (refeição).

Cada refeição tem horário, descrição, quantidades e substituições.
"""

from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship
from datetime import date

from database import Base


class NutritionPlan(Base):
    __tablename__ = "nutrition_plans"

    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    criado_por = Column(Integer, ForeignKey("users.id"))   # nutricionista

    nome = Column(String(120), default="Plano Alimentar")
    data = Column(Date, default=date.today)
    objetivo = Column(String(200))
    calorias_alvo = Column(Integer)

    patient = relationship("Patient", back_populates="nutrition_plans")
    meals = relationship("Meal", back_populates="plan", cascade="all, delete-orphan")


class Meal(Base):
    __tablename__ = "meals"

    id = Column(Integer, primary_key=True)
    plan_id = Column(Integer, ForeignKey("nutrition_plans.id"), nullable=False)

    horario = Column(String(20))          # ex.: "08:00"
    nome = Column(String(80))             # Café da manhã, Almoço, Lanche...
    descricao = Column(String(400))       # alimentos e quantidades
    substituicoes = Column(String(400))   # lista de substituições

    plan = relationship("NutritionPlan", back_populates="meals")
