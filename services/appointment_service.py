"""
Serviço de agenda. Compartilhado entre paciente (cria/cancela os próprios)
e profissionais (veem os agendamentos onde são o profissional).
"""

from datetime import datetime, timedelta
from database import get_session
import models as m


def criar_agendamento(patient_id, company_id, profissional_id, tipo, inicio, observacao=""):
    """Cria agendamento, evitando conflito de horário do profissional."""
    fim = inicio + timedelta(hours=1)
    with get_session() as db:
        if profissional_id:
            conflito = (db.query(m.Appointment)
                        .filter(m.Appointment.profissional_id == profissional_id,
                                m.Appointment.status != "Cancelado",
                                m.Appointment.inicio < fim,
                                m.Appointment.inicio >= inicio - timedelta(hours=1))
                        .first())
            if conflito:
                raise ValueError("Horário indisponível para este profissional.")
        db.add(m.Appointment(patient_id=patient_id, company_id=company_id,
                             profissional_id=profissional_id, tipo=tipo,
                             inicio=inicio, fim=fim, status="Agendado",
                             observacao=observacao))


def cancelar(appointment_id):
    with get_session() as db:
        a = db.get(m.Appointment, appointment_id)
        if a:
            a.status = "Cancelado"


def atualizar_status(appointment_id, status):
    with get_session() as db:
        a = db.get(m.Appointment, appointment_id)
        if a:
            a.status = status


def profissionais_da_empresa(company_id):
    """Lista profissionais (id, nome, especialidade) de uma empresa para agendar."""
    with get_session() as db:
        rows = (db.query(m.User, m.Professional)
                .join(m.Professional, m.Professional.user_id == m.User.id)
                .filter(m.User.company_id == company_id).all())
        return [{"id": u.id, "nome": u.nome, "especialidade": prof.especialidade}
                for u, prof in rows]


def agenda_do_profissional(profissional_id):
    with get_session() as db:
        rows = (db.query(m.Appointment, m.User)
                .join(m.Patient, m.Patient.id == m.Appointment.patient_id)
                .join(m.User, m.User.id == m.Patient.user_id)
                .filter(m.Appointment.profissional_id == profissional_id)
                .order_by(m.Appointment.inicio).all())
        return [{
            "id": a.id, "tipo": a.tipo, "inicio": a.inicio, "status": a.status,
            "paciente": u.nome, "observacao": a.observacao,
        } for a, u in rows]
