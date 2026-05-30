"""Importa todos os models para registrá-los na metadata da Base."""

from .company import Company, Subscription
from .patient import User, Patient, Professional, ROLES
from .bodylog import BodyLog
from .workout import Workout, Exercise
from .nutrition import NutritionPlan, Meal
from .medical_record import MedicalRecord, PhysiotherapyRecord
from .appointment import Appointment, TIPOS_AGENDAMENTO, STATUS_AGENDAMENTO
from .upload import Upload, CATEGORIAS_UPLOAD

__all__ = [
    "Company", "Subscription",
    "User", "Patient", "Professional", "ROLES",
    "BodyLog",
    "Workout", "Exercise",
    "NutritionPlan", "Meal",
    "MedicalRecord", "PhysiotherapyRecord",
    "Appointment", "TIPOS_AGENDAMENTO", "STATUS_AGENDAMENTO",
    "Upload", "CATEGORIAS_UPLOAD",
]
