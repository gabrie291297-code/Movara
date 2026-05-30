"""
IA MOVARA — motor de insights baseado em regras (funciona 100% offline).

Analisa dados reais do paciente e gera mensagens no estilo dos exemplos do
prompt: evolução de desempenho, equilíbrio de treino, hidratação, risco de
abandono. Não usa rede nem API externa — é determinístico e explicável.

Para plugar uma IA real (ex.: API da Anthropic) no futuro, basta criar uma
função gerar_insights_llm() com a mesma assinatura e trocar a chamada na página.
"""

from datetime import date, timedelta
from collections import Counter

from services.patient_service import (
    listar_body_logs, listar_workouts, get_nutrition_plan,
)


def _pct_change(inicio, fim):
    if not inicio:
        return 0
    return round(100 * (fim - inicio) / abs(inicio), 1)


def gerar_insights(patient_id):
    """Retorna lista de insights: {tipo, icone, texto}. tipo ∈ positivo/atencao/alerta."""
    insights = []
    logs = listar_body_logs(patient_id)
    workouts = listar_workouts(patient_id)

    # ---------- 1. Evolução de composição corporal ----------
    pesos = [l["peso_kg"] for l in logs if l["peso_kg"]]
    gorduras = [l["percentual_gordura"] for l in logs if l["percentual_gordura"]]
    massas = [l["massa_muscular_kg"] for l in logs if l["massa_muscular_kg"]]

    if len(gorduras) >= 2:
        delta = _pct_change(gorduras[0], gorduras[-1])
        if delta < -2:
            insights.append({"tipo": "positivo", "icone": "🔥",
                             "texto": f"Seu percentual de gordura caiu {abs(delta)}% no período. Excelente evolução!"})
        elif delta > 3:
            insights.append({"tipo": "atencao", "icone": "⚠️",
                             "texto": f"Seu percentual de gordura subiu {delta}%. Vale revisar dieta e frequência de treino."})

    if len(massas) >= 2 and massas[-1] > massas[0]:
        ganho = round(massas[-1] - massas[0], 1)
        insights.append({"tipo": "positivo", "icone": "💪",
                         "texto": f"Você ganhou {ganho} kg de massa muscular. Seu desempenho está numa boa trajetória."})

    # ---------- 2. Desempenho (proxy: carga total movida nos treinos) ----------
    concluidos = [w for w in workouts if w["concluido"]]
    if len(concluidos) >= 4:
        # divide em duas metades temporais e compara carga média
        ordenados = sorted(concluidos, key=lambda w: w["data"] or date.min)
        metade = len(ordenados) // 2
        def carga_media(grupo):
            cargas = [e["carga_kg"] for w in grupo for e in w["exercicios"] if e["carga_kg"]]
            return sum(cargas) / len(cargas) if cargas else 0
        antes, depois = carga_media(ordenados[:metade]), carga_media(ordenados[metade:])
        if antes > 0:
            evol = _pct_change(antes, depois)
            if evol > 5:
                insights.append({"tipo": "positivo", "icone": "📈",
                                 "texto": f"Seu desempenho aumentou {evol}% nas cargas recentes. Continue assim!"})

    # ---------- 3. Equilíbrio de grupos musculares ----------
    grupos = Counter(w["grupo_muscular"] for w in concluidos if w["grupo_muscular"])
    if grupos:
        pernas = grupos.get("Pernas", 0)
        total = sum(grupos.values())
        if total >= 4 and pernas / total < 0.15:
            insights.append({"tipo": "atencao", "icone": "🦵",
                             "texto": "Você está treinando menos pernas do que o recomendado. Equilibre o volume entre grupos."})

    # ---------- 4. Hidratação ----------
    hidr = [l["hidratacao_litros"] for l in logs if l["hidratacao_litros"]]
    if hidr:
        media = sum(hidr) / len(hidr)
        if media < 2.0:
            insights.append({"tipo": "atencao", "icone": "💧",
                             "texto": f"Sua hidratação está abaixo da meta (média {media:.1f}L/dia, ideal ~2,5L)."})

    # ---------- 5. Sono ----------
    sonos = [l["qualidade_sono"] for l in logs if l["qualidade_sono"]]
    if sonos and sum(sonos) / len(sonos) < 3:
        insights.append({"tipo": "atencao", "icone": "😴",
                         "texto": "Sua qualidade de sono está baixa. O descanso é parte essencial da recuperação."})

    # ---------- 6. Risco de abandono (frequência caindo) ----------
    if workouts:
        recentes = [w for w in workouts if w["data"] and w["data"] >= date.today() - timedelta(days=14)]
        if len(recentes) == 0:
            insights.append({"tipo": "alerta", "icone": "🚨",
                             "texto": "Seu risco de abandono aumentou: nenhum treino nas últimas 2 semanas. Que tal retomar hoje?"})
        elif len([w for w in recentes if w["concluido"]]) <= 1:
            insights.append({"tipo": "atencao", "icone": "📉",
                             "texto": "Sua frequência de treino caiu nas últimas semanas. Pequenos passos contam — bora voltar ao ritmo!"})

    # ---------- 7. Dor persistente ----------
    dores = [l["nivel_dor"] for l in logs[-5:] if l["nivel_dor"] is not None]
    if dores and sum(d >= 6 for d in dores) >= 2:
        insights.append({"tipo": "alerta", "icone": "🩹",
                         "texto": "Você relatou dor alta em vários registros recentes. Considere conversar com seu fisioterapeuta."})

    # ---------- Mensagem padrão se nada disparou ----------
    if not insights:
        insights.append({"tipo": "positivo", "icone": "✅",
                         "texto": "Seus indicadores estão estáveis. Continue registrando seus dados para insights mais precisos!"})

    return insights


def responder_pergunta(patient_id, pergunta):
    """Mini-assistente: responde perguntas frequentes com base nos dados reais."""
    q = pergunta.lower()
    logs = listar_body_logs(patient_id)
    workouts = listar_workouts(patient_id)

    if any(t in q for t in ["peso", "emagrec", "gordura"]):
        pesos = [l["peso_kg"] for l in logs if l["peso_kg"]]
        if len(pesos) >= 2:
            d = round(pesos[-1] - pesos[0], 1)
            return f"Seu peso variou {d:+.1f} kg desde o primeiro registro (atual: {pesos[-1]:.1f} kg)."
        return "Ainda não tenho registros de peso suficientes. Registre na aba Evolução."

    if any(t in q for t in ["treino", "frequência", "frequencia", "musculo", "músculo"]):
        concl = sum(1 for w in workouts if w["concluido"])
        return f"Você concluiu {concl} treino(s) registrados. Mantenha a consistência para melhores resultados!"

    if any(t in q for t in ["água", "agua", "hidrat"]):
        hidr = [l["hidratacao_litros"] for l in logs if l["hidratacao_litros"]]
        if hidr:
            return f"Sua média de hidratação é {sum(hidr)/len(hidr):.1f} L/dia. A meta recomendada é ~2,5 L."
        return "Sem registros de hidratação ainda."

    if any(t in q for t in ["dor", "lesão", "lesao"]):
        dores = [l["nivel_dor"] for l in logs if l["nivel_dor"] is not None]
        if dores:
            return f"Seu nível de dor médio recente é {sum(dores)/len(dores):.1f} (EVA 0-10)."
        return "Sem registros de dor. Se sentir desconforto, registre e avise seu fisioterapeuta."

    return ("Posso analisar seu peso, treinos, hidratação e dor. "
            "Pergunte algo como 'como está meu peso?' ou veja os insights gerados acima.")
