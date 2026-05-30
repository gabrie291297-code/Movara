"""
Models de identidade: User (base de login), Patient (paciente/aluno) e
Professional (fisioterapeuta, nutricionista, médico).

User é a conta de autenticação. Conforme o papel (role), ela se associa a um
perfil estendido de Patient ou Professional.
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Date
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base

# Papéis possíveis no sistema
ROLES = ["paciente", "fisioterapeuta", "nutricionista", "medico", "admin"]


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    nome = Column(String(120), nullable=False)
    email = Column(String(160), unique=True, nullable=False)
    senha_hash = Column(String(256), nullable=False)
    role = Column(String(30), nullable=False, default="paciente")
    created_at = Column(DateTime, default=datetime.utcnow)

    company = relationship("Company", back_populates="users")
    patient = relationship("Patient", back_populates="user", uselist=False,
                           cascade="all, delete-orphan")
    professional = relationship("Professional", back_populates="user", uselist=False,
                                cascade="all, delete-orphan")


class Patient(Base):
    """Perfil estendido de paciente/aluno."""
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)

    data_nascimento = Column(Date)
    sexo = Column(String(20))
    altura_cm = Column(Float)             # altura em centímetros
    peso_kg = Column(Float)               # peso atual
    percentual_gordura = Column(Float)
    objetivo = Column(String(200))        # ex.: "Hipertrofia", "Emagrecimento", "Reabilitação"

    user = relationship("User", back_populates="patient")

    # Dados gerados pelo próprio paciente
    body_logs = relationship("BodyLog", back_populates="patient", cascade="all, delete-orphan")
    workouts = relationship("Workout", back_populates="patient", cascade="all, delete-orphan")
    nutrition_plans = relationship("NutritionPlan", back_populates="patient", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="patient", cascade="all, delete-orphan")
    uploads = relationship("Upload", back_populates="patient", cascade="all, delete-orphan")
    medical_records = relationship("MedicalRecord", back_populates="patient", cascade="all, delete-orphan")
    physio_records = relationship("PhysiotherapyRecord", back_populates="patient", cascade="all, delete-orphan")


class Professional(Base):
    """Perfil estendido de profissional de saúde."""
    __tablename__ = "professionals"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)

    especialidade = Column(String(80))   # Fisioterapia, Nutrição, Medicina...
    registro = Column(String(40))        # CREFITO, CRN, CRM...
    bio = Column(String(400))

    user = relationship("User", back_populates="professional")
