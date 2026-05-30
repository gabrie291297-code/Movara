"""
Serviço dos profissionais (fisio, nutri, médico). Sempre filtra por company_id
para manter o isolamento multiempresa.
"""

from datetime import date
from database import get_session
import models as m


def pacientes_da_empresa(company_id):
    """Lista pacientes (com nome do usuário) da empresa do profissional."""
    with get_session() as db:
        rows = (db.query(m.Patient, m.User)
                .join(m.User, m.User.id == m.Patient.user_id)
                .filter(m.Patient.company_id == company_id).all())
        return [{
            "patient_id": p.id, "nome": u.nome, "email": u.email,
            "objetivo": p.objetivo, "peso_kg": p.peso_kg,
            "percentual_gordura": p.percentual_gordura, "altura_cm": p.altura_cm,
        } for p, u in rows]


# ---------------- Fisioterapia ----------------

def registrar_fisio(patient_id, company_id, fisio_id, dados: dict):
    with get_session() as db:
        db.add(m.PhysiotherapyRecord(patient_id=patient_id, company_id=company_id,
                                     fisio_id=fisio_id, **dados))


def historico_fisio(patient_id):
    with get_session() as db:
        rows = (db.query(m.PhysiotherapyRecord)
                .filter(m.PhysiotherapyRecord.patient_id == patient_id)
                .order_by(m.PhysiotherapyRecord.data.desc()).all())
        return [{
            "data": r.data, "diagnostico_funcional": r.diagnostico_funcional,
            "escala_eva": r.escala_eva, "mobilidade": r.mobilidade,
            "exercicios_prescritos": r.exercicios_prescritos, "evolucao": r.evolucao,
        } for r in rows]


# ---------------- Médico ----------------

def registrar_prontuario(patient_id, company_id, medico_id, dados: dict):
    with get_session() as db:
        db.add(m.MedicalRecord(patient_id=patient_id, company_id=company_id,
                               medico_id=medico_id, **dados))


def historico_medico(patient_id):
    with get_session() as db:
        rows = (db.query(m.MedicalRecord)
                .filter(m.MedicalRecord.patient_id == patient_id)
                .order_by(m.MedicalRecord.data.desc()).all())
        return [{
            "data": r.data, "queixa": r.queixa, "historico": r.historico,
            "diagnostico": r.diagnostico, "prescricao": r.prescricao,
            "encaminhamento": r.encaminhamento,
        } for r in rows]


# ---------------- Prescrição de treino (fisio prescreve exercícios) ----------------

def prescrever_treino(patient_id, company_id, prof_id, nome, grupo, exercicios: list, obs=""):
    """exercicios: lista de dicts {nome, series, repeticoes, descanso_seg, carga_kg, observacao}"""
    with get_session() as db:
        wk = m.Workout(patient_id=patient_id, company_id=company_id, criado_por=prof_id,
                       nome=nome, grupo_muscular=grupo, data=date.today(), observacoes=obs)
        db.add(wk)
        db.flush()
        for ex in exercicios:
            db.add(m.Exercise(workout_id=wk.id, **ex))


# ---------------- KPIs de dashboard profissional ----------------

def kpis_fisio(company_id, fisio_id):
    with get_session() as db:
        pacientes = db.query(m.Patient).filter(m.Patient.company_id == company_id).count()
        registros = (db.query(m.PhysiotherapyRecord)
                     .filter(m.PhysiotherapyRecord.fisio_id == fisio_id).count())
        # EVA médio recente como proxy de "dor média"
        evas = [r.escala_eva for r in
                db.query(m.PhysiotherapyRecord)
                .filter(m.PhysiotherapyRecord.company_id == company_id).all()
                if r.escala_eva is not None]
        eva_medio = round(sum(evas) / len(evas), 1) if evas else 0
        # "Risco de lesão": pacientes com EVA alto (>=6) no último registro
        risco = sum(1 for e in evas if e >= 6)
        return {"pacientes": pacientes, "registros": registros,
                "eva_medio": eva_medio, "risco": risco}


def kpis_medico(company_id, medico_id):
    with get_session() as db:
        pacientes = db.query(m.Patient).filter(m.Patient.company_id == company_id).count()
        prontuarios = (db.query(m.MedicalRecord)
                       .filter(m.MedicalRecord.medico_id == medico_id).count())
        consultas = (db.query(m.Appointment)
                     .filter(m.Appointment.company_id == company_id,
                             m.Appointment.tipo == "Consulta médica").count())
        encaminhamentos = sum(1 for r in
                              db.query(m.MedicalRecord)
                              .filter(m.MedicalRecord.company_id == company_id).all()
                              if r.encaminhamento)
        return {"pacientes": pacientes, "prontuarios": prontuarios,
                "consultas": consultas, "encaminhamentos": encaminhamentos}
