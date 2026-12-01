import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ---------------------------------------------------------------------------
# Padrões visuais, iguais em todos os gráficos
# ---------------------------------------------------------------------------
COR_EVASAO = "#D62728"        # vermelho = evasão (G1, G6 e "Evadiu")
COR_FORUM = "#4C72B0"         # azul-escuro = participação no fórum (G2)
COR_TUTORIA = "#7F7F7F"       # linha tracejada cinza de fev/2024

CORES_SITUACAO = {"Evadiu": COR_EVASAO, "Permaneceu": "#1F77B4"}
CORES_BOLSA = {"Sim": "#2CA02C", "Não": "#FF7F0E"}

ORDEM = {
    "area_curso": ["Tecnologia", "Gestão", "Saúde", "Educação"],
    "possui_bolsa": ["Sim", "Não"],
    "modalidade_ingresso": ["Vestibular", "ENEM", "Transferência", "Portador de diploma"],
    "turno_preferencial": ["Manhã", "Tarde", "Noite", "Madrugada"],
    "situacao": ["Permaneceu", "Evadiu"],
}

INICIO_TUTORIA = pd.Timestamp("2024-02-01")


def _layout(fig, titulo):
    """Aplica o mesmo visual a todos os gráficos."""
    fig.update_layout(
        title=dict(text=titulo, x=0, xanchor="left"),
        template="plotly_white",
        separators=",.",              # 35,1% em vez de 35.1%
        margin=dict(l=10, r=10, t=60, b=10),
        # caixa do mouse: fundo branco com texto escuro, legível no tema claro e no escuro
        hoverlabel=dict(
            bgcolor="white",
            bordercolor="#BFBFBF",
            font=dict(color="#222222", size=13),
        ),
    )
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)
    return fig


def _sem_dados(titulo):
    """Gráfico vazio com aviso, para quando os filtros não deixam nenhuma linha."""
    fig = go.Figure()
    fig.add_annotation(
        text="Sem dados para os filtros escolhidos",
        x=0.5, y=0.5, xref="paper", yref="paper",
        showarrow=False, font=dict(size=14, color=COR_TUTORIA),
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _layout(fig, titulo)


def _marcar_tutoria(fig, meses):
    """Linha tracejada em fev/2024, só se esse mês estiver no período filtrado."""
    if meses.min() <= INICIO_TUTORIA <= meses.max():
        fig.add_shape(
            type="line", x0=INICIO_TUTORIA, x1=INICIO_TUTORIA, y0=0, y1=1,
            yref="paper", line=dict(color=COR_TUTORIA, dash="dash", width=1.5),
        )
        fig.add_annotation(
            x=INICIO_TUTORIA, y=1, yref="paper", text="Início da tutoria ativa",
            showarrow=False, xanchor="left", yanchor="top", xshift=4,
            font=dict(color=COR_TUTORIA, size=12),
        )
    return fig


# ---------------------------------------------------------------------------
# P1 – evolução no tempo
# ---------------------------------------------------------------------------
def grafico_evasao_mensal(df):
    titulo = "Taxa de evasão por mês de matrícula"
    if df.empty:
        return _sem_dados(titulo)

    mensal = (
        df.groupby("mes")
        .agg(taxa=("evadiu", "mean"), matriculas=("evadiu", "size"))
        .reset_index()
    )

    fig = px.line(mensal, x="mes", y="taxa", markers=True, custom_data=["matriculas"])
    fig.update_traces(
        line_color=COR_EVASAO,
        hovertemplate="%{x|%m/%Y}<br>Taxa de evasão: %{y:.1%}"
                      "<br>Matrículas: %{customdata[0]:,}<extra></extra>",
    )
    fig.update_xaxes(title="Mês de matrícula")
    fig.update_yaxes(title="Taxa de evasão (%)", tickformat=".0%", rangemode="tozero")

    _marcar_tutoria(fig, mensal["mes"])
    return _layout(fig, titulo)


def grafico_forum_mensal(df):
    titulo = "Mensagens no fórum nos primeiros 30 dias, por mês de matrícula"
    if df.empty:
        return _sem_dados(titulo)

    mensal = (
        df.groupby("mes")
        .agg(media_mensagens=("num_mensagens_forum", "mean"))
        .reset_index()
    )

    fig = px.line(mensal, x="mes", y="media_mensagens", markers=True)
    fig.update_traces(
        line_color=COR_FORUM,
        hovertemplate="%{x|%m/%Y}<br>Média: %{y:.2f} mensagens por aluno<extra></extra>",
    )
    fig.update_xaxes(title="Mês de matrícula")
    fig.update_yaxes(title="Mensagens por aluno (média)", rangemode="tozero")

    _marcar_tutoria(fig, mensal["mes"])
    return _layout(fig, titulo)


# ---------------------------------------------------------------------------
# P2 – perfis de aluno
# ---------------------------------------------------------------------------
def grafico_evasao_area_bolsa(df):
    titulo = "Taxa de evasão por área do curso e bolsa"
    if df.empty:
        return _sem_dados(titulo)

    dados = (
        df.groupby(["area_curso", "possui_bolsa"], observed=True)["evadiu"]
        .agg(taxa="mean", matriculas="size")
        .reset_index()
    )

    fig = px.bar(
        dados, x="area_curso", y="taxa", color="possui_bolsa", barmode="group",
        text="taxa", custom_data=["possui_bolsa", "matriculas"],
        color_discrete_map=CORES_BOLSA,
        category_orders={k: ORDEM[k] for k in ["area_curso", "possui_bolsa"]},
        labels={"possui_bolsa": "Bolsista"},
    )
    fig.update_traces(
        texttemplate="%{text:.1%}", textposition="outside",
        hovertemplate="%{x} · bolsista: %{customdata[0]}<br>Taxa de evasão: %{y:.1%}"
                      "<br>Matrículas: %{customdata[1]:,}<extra></extra>",
    )
    fig.update_xaxes(title="Área do curso")
    fig.update_yaxes(title="Taxa de evasão (%)", tickformat=".0%", rangemode="tozero")
    return _layout(fig, titulo)


def grafico_evasao_perfil(df):
    titulo = "Taxa de evasão por forma de ingresso e turno"
    if df.empty:
        return _sem_dados(titulo)

    tabela = (
        df.groupby(["modalidade_ingresso", "turno_preferencial"], observed=True)["evadiu"]
        .mean()
        .unstack("turno_preferencial")
    )
    # ordem fixa das linhas e colunas (só as que existem depois do filtro)
    linhas = [c for c in ORDEM["modalidade_ingresso"] if c in tabela.index]
    colunas = [c for c in ORDEM["turno_preferencial"] if c in tabela.columns]
    tabela = tabela.loc[linhas, colunas]

    fig = px.imshow(
        tabela, text_auto=".1%", aspect="auto", color_continuous_scale="Reds",
        labels={"x": "Turno", "y": "Forma de ingresso", "color": "Taxa de evasão"},
    )
    fig.update_traces(
        hovertemplate="%{y} · %{x}<br>Taxa de evasão: %{z:.1%}<extra></extra>"
    )
    fig.update_coloraxes(colorbar=dict(tickformat=".0%", title="Evasão (%)"))
    fig.update_xaxes(title="Turno", side="bottom")
    fig.update_yaxes(title="Forma de ingresso")
    return _layout(fig, titulo)


# ---------------------------------------------------------------------------
# P3 – engajamento no primeiro mês
# ---------------------------------------------------------------------------
NOMES_METRICAS = {
    "num_acessos_30d": "Acessos à plataforma nos primeiros 30 dias",
    "nota_media_atividades": "Nota média nas atividades (0 a 10)",
    "tempo_plataforma_h_30d": "Tempo na plataforma nos primeiros 30 dias (h)",
    "num_mensagens_forum": "Mensagens no fórum nos primeiros 30 dias",
}


def grafico_engajamento(df, metrica="num_acessos_30d"):
    nome = NOMES_METRICAS.get(metrica, metrica)
    titulo = f"{nome}: quem evadiu x quem permaneceu"
    if df.empty:
        return _sem_dados(titulo)

    dados = df.copy()
    if "situacao" not in dados.columns:
        dados["situacao"] = dados["evadiu"].map({0: "Permaneceu", 1: "Evadiu"})

    fig = px.box(
        dados, x="situacao", y=metrica, color="situacao",
        color_discrete_map=CORES_SITUACAO,
        category_orders={"situacao": ORDEM["situacao"]},
    )
    fig.update_xaxes(title="Situação")
    fig.update_yaxes(title=nome)
    fig.update_layout(showlegend=False)
    return _layout(fig, titulo)


def grafico_evasao_atividades(df):
    titulo = "Taxa de evasão por número de atividades entregues no 1º mês"
    if df.empty:
        return _sem_dados(titulo)

    tabela = (
        df.groupby("num_atividades_entregues")
        .agg(taxa_evasao=("evadiu", "mean"), matriculas=("evadiu", "size"))
        .reset_index()
    )

    fig = px.bar(
        tabela, x="num_atividades_entregues", y="taxa_evasao",
        text="taxa_evasao", custom_data=["matriculas"],
    )
    fig.update_traces(
        marker_color=COR_EVASAO,
        texttemplate="%{text:.0%}", textposition="outside",
        hovertemplate="%{x} atividades<br>Taxa de evasão: %{y:.1%}"
                      "<br>Matrículas: %{customdata[0]:,}<extra></extra>",
    )
    fig.update_xaxes(title="Atividades entregues nos primeiros 30 dias (de 0 a 12)", dtick=1)
    fig.update_yaxes(title="Taxa de evasão (%)", tickformat=".0%", rangemode="tozero")
    return _layout(fig, titulo)