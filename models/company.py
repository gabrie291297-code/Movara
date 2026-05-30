"""
Model Company (empresa/tenant) e Subscription.

A MOVARA é multiempresa: academias, clínicas, consultórios e centros de
fisioterapia coexistem na mesma instalação. TODAS as entidades de dados
carregam company_id para isolar os dados de cada empresa.
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True)
    name = Column(String(160), nullable=False)
    tipo = Column(String(40), default="Academia")   # Academia, Clínica, Consultório, Centro de Fisioterapia
    cnpj = Column(String(20))
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos (todos os dados pertencem a uma empresa)
    users = relationship("User", back_populates="company", cascade="all, delete-orphan")
    subscription = relationship("Subscription", back_populates="company", uselist=False,
                                cascade="all, delete-orphan")


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    plano = Column(String(40), default="Starter")    # Starter, Pro, Enterprise
    valor_mensal = Column(Float, default=0.0)
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    company = relationship("Company", back_populates="subscription")
