"""
Popula a MOVARA com dados de demonstração: 2 empresas (multiempresa),
profissionais, pacientes, treinos, planos, registros, agendamentos e
histórico corporal. Idempotente: só roda se o banco estiver vazio.

Executado automaticamente pelo app.py na primeira inicialização.
"""

import random
from datetime import date, datetime, timedelta

from database import get_session, init_db
from services.auth_service import hash_senha
import models as m


def seed_if_empty():
    init_db()
    with get_session() as db:
        if db.query(m.Company).count() > 0:
            return  # já populado
    _run()


def _run():
    random.seed(7)
    with get_session() as db:
        # ---------- Empresa 1: Academia ----------
        c1 = m.Company(name="MOVARA Fit Academia", tipo="Academia", cnpj="11.111.111/0001-11")
        c2 = m.Company(name="Clínica Vida Plena", tipo="Clínica", cnpj="22.222.222/0001-22")
        db.add_all([c1, c2])
        db.flush()

        db.add(m.Subscription(company_id=c1.id, plano="Pro", valor_mensal=499))
        db.add(m.Subscription(company_id=c2.id, plano="Enterprise", valor_mensal=1299))

        # Admin global (vinculado à empresa 1, mas role admin)
        admin = m.User(company_id=c1.id, nome="Admin MOVARA", email="admin@movara.com",
                       senha_hash=hash_senha("admin123"), role="admin")
        db.add(admin)

        # ---------- Profissionais ----------
        fisio = m.User(company_id=c1.id, nome="Marina Fisio", email="fisio@movara.com",
                       senha_hash=hash_senha("123456"), role="fisioterapeuta")
        nutri = m.User(company_id=c1.id, nome="Rafael Nutri", email="nutri@movara.com",
                       senha_hash=hash_senha("123456"), role="nutricionista")
        medico = m.User(company_id=c2.id, nome="Dra. Helena Med", email="medico@movara.com",
                        senha_hash=hash_senha("123456"), role="medico")
        db.add_all([fisio, nutri, medico])
        db.flush()
        db.add(m.Professional(user_id=fisio.id, company_id=c1.id, especialidade="Fisioterapia", registro="CREFITO-12345"))
        db.add(m.Professional(user_id=nutri.id, company_id=c1.id, especialidade="Nutrição", registro="CRN-67890"))
        db.add(m.Professional(user_id=medico.id, company_id=c2.id, especialidade="Clínica Geral", registro="CRM-55555"))

        # ---------- Pacientes ----------
        objetivos = ["Hipertrofia", "Emagrecimento", "Reabilitação", "Condicionamento"]
        nomes = ["João Aluno", "Ana Paciente", "Carlos Silva", "Beatriz Souza", "Lucas Lima"]
        pacientes = []
        for i, nome in enumerate(nomes):
            comp = c1 if i < 3 else c2
            u = m.User(company_id=comp.id, nome=nome,
                       email=f"paciente{i+1}@movara.com",
                       senha_hash=hash_senha("123456"), role="paciente")
            db.add(u)
            db.flush()
            p = m.Patient(user_id=u.id, company_id=comp.id,
                          data_nascimento=date(1990 + i, 3, 10), sexo=random.choice(["M", "F"]),
                          altura_cm=random.choice([165, 170, 175, 180]),
                          peso_kg=round(random.uniform(60, 95), 1),
                          percentual_gordura=round(random.uniform(12, 30), 1),
                          objetivo=random.choice(objetivos))
            db.add(p)
            db.flush()
            pacientes.append(p)

            # Histórico corporal: 12 semanas de evolução
            base_peso = p.peso_kg + random.uniform(3, 8)
            base_gord = p.percentual_gordura + random.uniform(3, 6)
            for w in range(12):
                d = date.today() - timedelta(weeks=(11 - w))
                db.add(m.BodyLog(
                    patient_id=p.id, company_id=comp.id, data=d,
                    peso_kg=round(base_peso - w * random.uniform(0.2, 0.6), 1),
                    percentual_gordura=round(base_gord - w * random.uniform(0.2, 0.5), 1),
                    massa_muscular_kg=round(random.uniform(28, 40) + w * 0.15, 1),
                    humor=random.randint(3, 5), qualidade_sono=random.randint(2, 5),
                    hidratacao_litros=round(random.uniform(1.2, 3.0), 1),
                    nivel_dor=random.randint(0, 4),
                ))

            # Treinos
            grupos = ["Peito", "Costas", "Pernas", "Ombro"]
            exercicios_por_grupo = {
                "Peito": [("Supino reto", 80), ("Crucifixo", 20), ("Crossover", 25)],
                "Costas": [("Puxada frontal", 60), ("Remada curvada", 50), ("Barra fixa", 0)],
                "Pernas": [("Agachamento", 100), ("Leg press", 200), ("Cadeira extensora", 60)],
                "Ombro": [("Desenvolvimento", 40), ("Elevação lateral", 12), ("Encolhimento", 30)],
            }
            for j in range(6):
                g = random.choice(grupos)
                wdate = date.today() - timedelta(days=j * 4)
                wk = m.Workout(patient_id=p.id, company_id=comp.id, criado_por=fisio.id,
                               nome=f"Treino {g}", data=wdate, grupo_muscular=g,
                               concluido=(j > 0))
                db.add(wk)
                db.flush()
                for ex_nome, carga in exercicios_por_grupo[g]:
                    db.add(m.Exercise(workout_id=wk.id, nome=ex_nome, series=random.choice([3, 4]),
                                      repeticoes=random.choice(["10", "12", "8-12"]),
                                      descanso_seg=random.choice([45, 60, 90]),
                                      carga_kg=carga + random.uniform(0, 10),
                                      observacao="Manter execução controlada."))

            # Plano nutricional (1 por paciente da empresa 1)
            if comp.id == c1.id:
                np = m.NutritionPlan(patient_id=p.id, company_id=comp.id, criado_por=nutri.id,
                                     nome="Plano Padrão", objetivo=p.objetivo, calorias_alvo=random.choice([1800, 2200, 2600]))
                db.add(np)
                db.flush()
                refeicoes = [
                    ("07:30", "Café da manhã", "2 ovos, 2 fatias pão integral, 1 fruta", "Tapioca com queijo"),
                    ("12:30", "Almoço", "150g frango, arroz integral, salada, feijão", "Batata doce no lugar do arroz"),
                    ("16:00", "Lanche", "Iogurte natural, granola, banana", "Whey com aveia"),
                    ("20:00", "Jantar", "Peixe grelhado, legumes no vapor", "Omelete de claras"),
                ]
                for hora, refnome, desc, subs in refeicoes:
                    db.add(m.Meal(plan_id=np.id, horario=hora, nome=refnome, descricao=desc, substituicoes=subs))

            # Agendamentos
            for k in range(3):
                tipo = random.choice(m.TIPOS_AGENDAMENTO)
                inicio = datetime.now() + timedelta(days=random.randint(-5, 15), hours=random.randint(8, 17))
                prof_id = medico.id if comp.id == c2.id else random.choice([fisio.id, nutri.id])
                db.add(m.Appointment(patient_id=p.id, company_id=comp.id, profissional_id=prof_id,
                                     tipo=tipo, inicio=inicio, fim=inicio + timedelta(hours=1),
                                     status=random.choice(m.STATUS_AGENDAMENTO)))

            # Registros clínicos
            if comp.id == c2.id:
                db.add(m.MedicalRecord(patient_id=p.id, company_id=comp.id, medico_id=medico.id,
                                       queixa="Dor lombar recorrente", historico="Sedentarismo prévio",
                                       diagnostico="Lombalgia mecânica", prescricao="Anti-inflamatório + fisioterapia",
                                       encaminhamento="Fisioterapia"))
            db.add(m.PhysiotherapyRecord(patient_id=p.id, company_id=comp.id, fisio_id=fisio.id,
                                         diagnostico_funcional="Encurtamento de cadeia posterior",
                                         escala_eva=random.randint(2, 7), mobilidade="Reduzida em flexão de quadril",
                                         exercicios_prescritos="Alongamento + fortalecimento de core",
                                         evolucao="Melhora progressiva da dor"))

    print("Seed concluído: 2 empresas, profissionais e pacientes criados.")


if __name__ == "__main__":
    seed_if_empty()
