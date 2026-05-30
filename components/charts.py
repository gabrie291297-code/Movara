"""
Componente de gráficos da MOVARA usando Plotly.
Funções pequenas e reutilizáveis para evolução, frequência e aderência.
"""

import plotly.graph_objects as go
import plotly.express as px

MOVARA_GREEN = "#10b981"
MOVARA_BLUE = "#3b82f6"
MOVARA_AMBER = "#f59e0b"


def linha_evolucao(datas, valores, titulo, unidade="", cor=MOVARA_GREEN):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=datas, y=valores, mode="lines+markers",
        line=dict(color=cor, width=3), marker=dict(size=7),
        hovertemplate="%{x}<br>%{y} " + unidade + "<extra></extra>",
    ))
    fig.update_layout(title=titulo, height=320, margin=dict(l=10, r=10, t=40, b=10),
                      plot_bgcolor="white", yaxis_title=unidade)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#e5e7eb")
    return fig


def barras_frequencia(labels, valores, titulo, cor=MOVARA_BLUE):
    fig = go.Figure(go.Bar(x=labels, y=valores, marker_color=cor))
    fig.update_layout(title=titulo, height=320, margin=dict(l=10, r=10, t=40, b=10),
                      plot_bgcolor="white", yaxis_title="treinos")
    fig.update_yaxes(gridcolor="#e5e7eb")
    return fig


def gauge(valor, titulo, maximo=100, cor=MOVARA_GREEN):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=valor or 0,
        title={"text": titulo},
        gauge={"axis": {"range": [0, maximo]}, "bar": {"color": cor}},
    ))
    fig.update_layout(height=260, margin=dict(l=20, r=20, t=50, b=10))
    return fig


def pizza(labels, valores, titulo):
    fig = px.pie(names=labels, values=valores, title=titulo, hole=0.45)
    fig.update_layout(height=320, margin=dict(l=10, r=10, t=40, b=10))
    return fig


def multi_linha(series: dict, titulo, x_key="data", y_key="valor"):
    """series: {nome: [{x_key:..., y_key:...}, ...]}"""
    fig = go.Figure()
    cores = [MOVARA_GREEN, MOVARA_BLUE, MOVARA_AMBER, "#ef4444", "#8b5cf6"]
    for i, (nome, pts) in enumerate(series.items()):
        fig.add_trace(go.Scatter(
            x=[p[x_key] for p in pts], y=[p[y_key] for p in pts],
            mode="lines+markers", name=nome,
            line=dict(color=cores[i % len(cores)], width=2.5),
        ))
    fig.update_layout(title=titulo, height=340, margin=dict(l=10, r=10, t=40, b=10),
                      plot_bgcolor="white")
    fig.update_yaxes(gridcolor="#e5e7eb")
    return fig
