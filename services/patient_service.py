"""
Serviço de dados do paciente. Centraliza as consultas usadas pelas páginas
do paciente, sempre respeitando o isolamento por empresa (company_id).
"""

from datetime import date, datetime, timedelta
from database import get_session
import models as m


def get_patient_by_user(user_id):
    """Retorna o objeto Patient (destacado da sessão como dict) do usuário logado."""
    with get_session() as db:
        p = db.query(m.Patient).filter(m.Patient.user_id == user_id).first()
        if not p:
            return None
        return {
            "id": p.id, "user_id": p.user_id, "company_id": p.company_id,
            "altura_cm": p.altura_cm, "peso_kg": p.peso_kg,
            "percentual_gordura": p.percentual_gordura, "objetivo": p.objetivo,
            "sexo": p.sexo, "data_nascimento": p.data_nascimento,
        }


def atualizar_perfil(patient_id, dados: dict):
    with get_session() as db:
        p = db.get(m.Patient, patient_id)
        for k, v in dados.items():
            setattr(p, k, v)


def listar_body_logs(patient_id):
    with get_session() as db:
        rows = (db.query(m.BodyLog)
                .filter(m.BodyLog.patient_id == patient_id)
                .order_by(m.BodyLog.data).all())
        return [{
            "data": r.data, "peso_kg": r.peso_kg, "percentual_gordura": r.percentual_gordura,
            "massa_muscular_kg": r.massa_muscular_kg, "humor": r.humor,
            "qualidade_sono": r.qualidade_sono, "hidratacao_litros": r.hidratacao_litros,
            "nivel_dor": r.nivel_dor,
        } for r in rows]


def registrar_body_log(patient_id, company_id, dados: dict):
    with get_session() as db:
        db.add(m.BodyLog(patient_id=patient_id, company_id=company_id, **dados))
        # Atualiza o peso/gordura "atual" no perfil
        p = db.get(m.Patient, patient_id)
        if dados.get("peso_kg"):
            p.peso_kg = dados["peso_kg"]
        if dados.get("percentual_gordura"):
            p.percentual_gordura = dados["percentual_gordura"]


def listar_workouts(patient_id):
    with get_session() as db:
        rows = (db.query(m.Workout)
                .filter(m.Workout.patient_id == patient_id)
                .order_by(m.Workout.data.desc()).all())
        out = []
        for w in rows:
            out.append({
                "id": w.id, "nome": w.nome, "data": w.data,
                "grupo_muscular": w.grupo_muscular, "concluido": w.concluido,
                "observacoes": w.observacoes,
                "exercicios": [{
                    "nome": e.nome, "series": e.series, "repeticoes": e.repeticoes,
                    "descanso_seg": e.descanso_seg, "carga_kg": e.carga_kg,
                    "video_url": e.video_url, "observacao": e.observacao,
                } for e in w.exercises],
            })
        return out


def progressao_carga(patient_id, exercicio_nome):
    """Histórico de carga de um exercício ao longo do tempo (progressão)."""
    with get_session() as db:
        rows = (db.query(m.Workout.data, m.Exercise.carga_kg)
                .join(m.Exercise, m.Exercise.workout_id == m.Workout.id)
                .filter(m.Workout.patient_id == patient_id,
                        m.Exercise.nome == exercicio_nome)
                .order_by(m.Workout.data).all())
        return [{"data": r[0], "carga_kg": r[1]} for r in rows]


def nomes_exercicios(patient_id):
    with get_session() as db:
        rows = (db.query(m.Exercise.nome)
                .join(m.Workout, m.Workout.id == m.Exercise.workout_id)
                .filter(m.Workout.patient_id == patient_id)
                .distinct().all())
        return sorted(r[0] for r in rows)


def frequencia_semanal(patient_id, semanas=8):
    """Conta treinos concluídos por semana nas últimas N semanas."""
    logs = listar_workouts(patient_id)
    hoje = date.today()
    buckets = {}
    for s in range(semanas):
        ini = hoje - timedelta(days=hoje.weekday() + 7 * s)
        buckets[ini] = 0
    for w in logs:
        if not w["concluido"] or not w["data"]:
            continue
        wd = w["data"]
        semana_ini = wd - timedelta(days=wd.weekday())
        if semana_ini in buckets:
            buckets[semana_ini] += 1
    return sorted(buckets.items())


def get_nutrition_plan(patient_id):
    with get_session() as db:
        np = (db.query(m.NutritionPlan)
              .filter(m.NutritionPlan.patient_id == patient_id)
              .order_by(m.NutritionPlan.data.desc()).first())
        if not np:
            return None
        return {
            "id": np.id, "nome": np.nome, "objetivo": np.objetivo,
            "calorias_alvo": np.calorias_alvo,
            "meals": [{
                "horario": me.horario, "nome": me.nome,
                "descricao": me.descricao, "substituicoes": me.substituicoes,
            } for me in sorted(np.meals, key=lambda x: x.horario or "")],
        }


def listar_appointments(patient_id):
    with get_session() as db:
        rows = (db.query(m.Appointment)
                .filter(m.Appointment.patient_id == patient_id)
                .order_by(m.Appointment.inicio).all())
        return [{
            "id": a.id, "tipo": a.tipo, "inicio": a.inicio, "fim": a.fim,
            "status": a.status, "observacao": a.observacao,
        } for a in rows]


def imc(peso_kg, altura_cm):
    if not peso_kg or not altura_cm:
        return None
    h = altura_cm / 100.0
    return round(peso_kg / (h * h), 1)


def classificacao_imc(valor):
    if valor is None:
        return "—"
    if valor < 18.5:
        return "Abaixo do peso"
    if valor < 25:
        return "Peso normal"
    if valor < 30:
        return "Sobrepeso"
    return "Obesidade"
