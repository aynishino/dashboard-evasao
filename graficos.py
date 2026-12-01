import pandas as pd
import plotly.express as px


def grafico_evasao_mensal(df):
    mensal = (
        df.groupby("mes")
        .agg(taxa=("evadiu", "mean"))
        .reset_index()
    )

    fig = px.line(
        mensal,
        x="mes",
        y="taxa",
        markers=True,
        title="Evolução mensal da taxa de evasão",
        labels={
            "mes": "Mês de matrícula",
            "taxa": "Taxa de evasão"
        }
    )

    fig.update_yaxes(tickformat=".0%")

    fig.add_vline(
        x="2024-02-01",
        line_dash="dash",
        annotation_text="Início da tutoria ativa"
    )

    return fig


def grafico_forum_mensal(df):
    mensal = (
        df.groupby("mes")
        .agg(media_mensagens=("num_mensagens_forum", "mean"))
        .reset_index()
    )

    fig = px.line(
        mensal,
        x="mes",
        y="media_mensagens",
        markers=True,
        title="Média mensal de mensagens no fórum",
        labels={
            "mes": "Mês",
            "media_mensagens": "Média de mensagens"
        }
    )

    fig.add_vline(
        x="2024-02-01",
        line_dash="dash",
        annotation_text="Início da tutoria ativa"
    )

    return fig


def grafico_evasao_area_bolsa(df):
    dados = (
        df.groupby(["area_curso", "possui_bolsa"])["evadiu"]
        .mean()
        .reset_index()
    )

    fig = px.bar(
        dados,
        x="area_curso",
        y="evadiu",
        color="possui_bolsa",
        barmode="group",
        title="Taxa de evasão por área e bolsa",
        labels={
            "area_curso": "Área do curso",
            "evadiu": "Taxa de evasão",
            "possui_bolsa": "Possui bolsa"
        }
    )

    fig.update_yaxes(tickformat=".0%")

    return fig


def grafico_evasao_perfil(df):
    dados = (
        df.groupby(
            ["modalidade_ingresso", "turno_preferencial"],
            observed=True
        )["evadiu"]
        .mean()
        .reset_index()
    )

    tabela = dados.pivot(
        index="modalidade_ingresso",
        columns="turno_preferencial",
        values="evadiu"
    )

    fig = px.imshow(
        tabela,
        text_auto=".1%",
        aspect="auto",
        color_continuous_scale="Reds",
        title="Evasão por modalidade de ingresso e turno",
        labels={
            "x": "Turno preferencial",
            "y": "Modalidade de ingresso",
            "color": "Taxa de evasão"
        }
    )

    return fig


def grafico_engajamento(df, metrica="num_acessos_30d"):
    nomes = {
        "num_acessos_30d": "Número de acessos nos últimos 30 dias",
        "nota_media_atividades": "Nota média das atividades"
    }

    dados = df.copy()
    dados["situação"] = dados["evadiu"].map({
        0: "Permaneceu",
        1: "Evadiu"
    })

    fig = px.box(
        dados,
        x="situação",
        y=metrica,
        color="situação",
        title=f"{nomes[metrica]} por situação da matrícula",
        labels={
            "situação": "Situação",
            metrica: nomes[metrica]
        }
    )

    return fig


def grafico_evasao_atividades(df):
    if df.empty:
        return px.bar(title="Sem dados para exibir")

    tabela = (
        df.groupby("num_atividades_entregues")
        .agg(taxa_evasao=("evadiu", "mean"))
        .reset_index()
    )

    fig = px.bar(
        tabela,
        x="num_atividades_entregues",
        y="taxa_evasao",
        title="Taxa de evasão por número de atividades entregues",
        labels={
            "num_atividades_entregues": "Atividades entregues",
            "taxa_evasao": "Taxa de evasão"
        }
    )

    fig.update_layout(
        yaxis_tickformat=".0%",
        xaxis_title="Número de atividades entregues",
        yaxis_title="Taxa de evasão"
    )

    return fig