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


def br(valor, formato):
    """Formata número no padrão brasileiro: br(0.298, ".1%") -> "29,8%"."""
    texto = format(valor, formato)
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


#configuração
st.set_page_config(
    page_title="Evasão em cursos EAD",
    page_icon="📉",
    layout="wide"
)


#carregamento dos dados
df = carregar_dados()


#cabeçalho
st.title("Evasão em cursos a distância")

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
    st.info("Escolha a data final do período na barra lateral.")
    st.stop()


if filtrado.empty:
    st.warning("Nenhuma matrícula encontrada para os filtros selecionados.")
    st.stop()


#indicadores
indicadores = calcular_indicadores(filtrado)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total de matrículas",
    br(indicadores["total_matriculas"], ",")
)

col2.metric(
    "Taxa de evasão",
    br(indicadores["taxa_evasao"], ".1%")
)

col3.metric(
    "Média de atividades entregues (de 12)",
    br(indicadores["media_atividades"], ".1f")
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
            br(linha["taxa_evasao"], ".1%"),
            br(int(linha["matriculas"]), ",") + " matrículas",
            delta_color="off"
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

    st.subheader("P1. Como a taxa de evasão variou ao longo do tempo, antes e depois da tutoria ativa?")

    st.plotly_chart(
        grafico_evasao_mensal(filtrado),
        width="stretch"
    )

    st.plotly_chart(
        grafico_forum_mensal(filtrado),
        width="stretch"
    )


#aba 2 - perfil dos estudantes
with aba_perfil:

    st.subheader("P2. Quais perfis de aluno diferem na taxa de evasão?")

    st.plotly_chart(
        grafico_evasao_area_bolsa(filtrado),
        width="stretch"
    )

    st.plotly_chart(
        grafico_evasao_perfil(filtrado),
        width="stretch"
    )


#aba 3 - engajamento
with aba_engajamento:

    st.subheader("P3. Como o engajamento no primeiro mês se relaciona com a evasão?")

    metrica = st.selectbox(
        "Selecione a métrica:",
        options=[
            "num_acessos_30d",
            "nota_media_atividades"
        ],
        format_func=lambda x: {
            "num_acessos_30d": "Acessos nos primeiros 30 dias",
            "nota_media_atividades": "Nota média nas atividades (0 a 10)"
        }[x]
    )

    st.plotly_chart(
        grafico_engajamento(filtrado, metrica),
        width="stretch"
    )

    st.plotly_chart(
        grafico_evasao_atividades(filtrado),
        width="stretch"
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
        "idade_media": "Idade média (anos)",
        "mensalidade_media": "Mensalidade média (R$)",
        "tempo_medio_plataforma": "Tempo médio na plataforma (h)"
    })

    st.dataframe(
        tabela_exibicao.style.format({
            "Matrículas": lambda v: br(v, ","),
            "Taxa de evasão": lambda v: br(v, ".1%"),
            "Idade média (anos)": lambda v: br(v, ".1f"),
            "Mensalidade média (R$)": lambda v: br(v, ",.2f"),
            "Tempo médio na plataforma (h)": lambda v: br(v, ".1f")
        }),
        width="stretch",
        hide_index=True
    )


#dados completos
with st.expander("Visualizar registros filtrados"):

    st.dataframe(
        filtrado,
        width="stretch",
        hide_index=True
    )