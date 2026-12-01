import streamlit as st
import pandas as pd

from dados import (
    carregar_dados,
    aplicar_filtros,
    calcular_indicadores,
    criar_tabela_agregada,
    calcular_comparacao_tutoria
)

from graficos import (
    grafico_evasao_mensal,
    grafico_forum_mensal,
    grafico_evasao_area_bolsa,
    grafico_evasao_perfil,
    grafico_engajamento,
    grafico_evasao_atividades
)


#configuração
st.set_page_config(
    page_title="Evasão em cursos EAD",
    page_icon="📉",
    layout="wide"
)


#carregamento dos dados
df = carregar_dados()


#cabeçalho
st.title("📉 Evasão em cursos a distância")

st.caption(
    "Análise de 50.000 matrículas entre janeiro de 2022 "
    "e junho de 2025."
)


#filtros
st.sidebar.header("Filtros")

areas_disponiveis = sorted(df["area_curso"].dropna().unique())

areas = st.sidebar.multiselect(
    "Área do curso",
    options=areas_disponiveis,
    default=areas_disponiveis
)

periodo = st.sidebar.date_input(
    "Período de matrícula",
    value=(
        df["data_matricula"].min().date(),
        df["data_matricula"].max().date()
    ),
    min_value=df["data_matricula"].min().date(),
    max_value=df["data_matricula"].max().date()
)


#aplicação dos filtros
if len(periodo) == 2:
    filtrado = aplicar_filtros(
        df,
        areas,
        (
            pd.Timestamp(periodo[0]),
            pd.Timestamp(periodo[1])
        )
    )
else:
    filtrado = df.iloc[0:0]


if filtrado.empty:
    st.warning("Nenhuma matrícula encontrada para os filtros selecionados.")
    st.stop()


#indicadores
indicadores = calcular_indicadores(filtrado)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total de matrículas",
    f"{indicadores['total_matriculas']:,}".replace(",", ".")
)

col2.metric(
    "Taxa de evasão",
    f"{indicadores['taxa_evasao']:.1%}"
)

col3.metric(
    "Média de atividades entregues",
    f"{indicadores['media_atividades']:.2f}"
)


#comparação da tutoria
st.subheader("Evasão antes e depois da tutoria ativa")

comparacao = calcular_comparacao_tutoria(filtrado)

if not comparacao.empty:
    colunas = st.columns(len(comparacao))

    for coluna, (_, linha) in zip(
        colunas,
        comparacao.iterrows()
    ):
        coluna.metric(
            f"Período {linha['periodo_tutoria']}",
            f"{linha['taxa_evasao']:.1%}",
            f"{int(linha['matriculas']):,} matrículas".replace(",", ".")
        )

st.caption(
    "A tutoria ativa foi introduzida em fevereiro de 2024. "
    "A comparação representa uma associação temporal e não demonstra causalidade."
)


#abas
aba_tempo, aba_perfil, aba_engajamento, aba_tabela = st.tabs([
    "Evolução temporal",
    "Perfil dos estudantes",
    "Engajamento",
    "Tabela agregada"
])


#aba 1 - evolução temporal
with aba_tempo:

    st.subheader("Evolução da evasão")

    st.plotly_chart(
        grafico_evasao_mensal(filtrado),
        use_container_width=True
    )

    st.subheader("Participação no fórum")

    st.plotly_chart(
        grafico_forum_mensal(filtrado),
        use_container_width=True
    )


#aba 2 - perfil dos estudantes
with aba_perfil:

    st.subheader("Evasão por área e bolsa")

    st.plotly_chart(
        grafico_evasao_area_bolsa(filtrado),
        use_container_width=True
    )

    st.subheader("Evasão por modalidade e turno")

    st.plotly_chart(
        grafico_evasao_perfil(filtrado),
        use_container_width=True
    )


#aba 3 - engajamento
with aba_engajamento:

    st.subheader("Engajamento dos estudantes")

    metrica = st.selectbox(
        "Selecione a métrica:",
        options=[
            "num_acessos_30d",
            "nota_media_atividades"
        ],
        format_func=lambda x: {
            "num_acessos_30d": "Número de acessos",
            "nota_media_atividades": "Nota média das atividades"
        }[x]
    )

    st.plotly_chart(
        grafico_engajamento(filtrado, metrica),
        use_container_width=True
    )

    st.subheader("Evasão por atividades entregues")

    st.plotly_chart(
        grafico_evasao_atividades(filtrado),
        use_container_width=True
    )


#aba 4 - tabela agregada
with aba_tabela:

    st.subheader("Estatísticas agregadas")

    dimensao = st.selectbox(
        "Agrupar por:",
        options=["area_curso", "uf"],
        format_func=lambda x: {
            "area_curso": "Área do curso",
            "uf": "Estado (UF)"
        }[x]
    )

    tabela = criar_tabela_agregada(
        filtrado,
        dimensao
    )

    tabela_exibicao = tabela.rename(columns={
        "area_curso": "Área do curso",
        "uf": "UF",
        "n_matriculas": "Matrículas",
        "taxa_evasao": "Taxa de evasão",
        "idade_media": "Idade média",
        "mensalidade_media": "Mensalidade média",
        "tempo_medio_plataforma": "Horas médias na plataforma"
    })

    st.dataframe(
        tabela_exibicao.style.format({
            "Taxa de evasão": "{:.1%}",
            "Idade média": "{:.1f}",
            "Mensalidade média": "R$ {:.2f}",
            "Horas médias na plataforma": "{:.1f}"
        }),
        use_container_width=True,
        hide_index=True
    )


#dados completos
with st.expander("Visualizar registros filtrados"):

    st.dataframe(
        filtrado,
        use_container_width=True,
        hide_index=True
    )