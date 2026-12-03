from pathlib import Path

import pandas as pd
import streamlit as st


#caminho do arquivo csv
DADOS = Path(__file__).parent / "dados" / "evasao_ead.csv"


#carregamento e pré-processamento
@st.cache_data
def carregar_dados() -> pd.DataFrame:

    df = pd.read_csv(DADOS)

    #conversão para o formato de data, o que permite realizar operações com datas 
    df["data_matricula"] = pd.to_datetime(df["data_matricula"])

    #criação de uma nova coluna com o mês da matrícula
    df["mes"] = df["data_matricula"].dt.to_period("M").dt.to_timestamp()

    #criação de uma nova coluna para identificar qual é o período da tutoria ativa
    df["periodo_tutoria"] = "Antes" #inicialmente todas as matrículas são classificadas como antes
    df.loc[
        df["data_matricula"] >= "2024-02-01",
        "periodo_tutoria"
    ] = "Depois" #classifica como depois as matrículas realizadas a partir de fevereiro de 2024, quando a tutoria foi implantada

    #situação da matrícula
    df["situacao"] = df["evadiu"].map({
        1: "Evadiu",
        0: "Permaneceu"
    })

    #criação de faixas etárias a partir da idade dos estudades
    df["faixa_etaria"] = pd.cut(
        df["idade"],
        bins=[-float("inf"), 22, 30, 40, float("inf")],
        labels=["Até 22", "23–30", "31–40", "41+"]
    )

    #ajuste/padronização dos nomes das categorias
    df["area_curso"] = df["area_curso"].replace({
        "tecnologia": "Tecnologia",
        "gestao": "Gestão",
        "saude": "Saúde",
        "educacao": "Educação"
    })

    df["modalidade_ingresso"] = df["modalidade_ingresso"].replace({
        "vestibular": "Vestibular",
        "enem": "ENEM",
        "transferencia": "Transferência",
        "portador_diploma": "Portador de diploma"
    })

    df["turno_preferencial"] = df["turno_preferencial"].replace({
        "manha": "Manhã",
        "tarde": "Tarde",
        "noite": "Noite",
        "madrugada": "Madrugada"
    })

    df["possui_bolsa"] = df["possui_bolsa"].replace({
        "sim": "Sim",
        "nao": "Não"
    })

    #corrigir notas médias das atividades dos estudantes que não entregaram nenhuma atividade.
    df.loc[
        df["num_atividades_entregues"] == 0,
        "nota_media_atividades"
    ] = float("nan") #dado ausente

    return df #retorna o dataframe com os dados carregados e preparados


#aplicação dos filtros
def aplicar_filtros(
    df: pd.DataFrame, #recebe dataframe original
    areas: list, #recebe as área selecionadas
    periodo: tuple #recebe o intervalo de datas escolhido pelo usuário
) -> pd.DataFrame:

    filtrado = df.copy()

    if areas:
        filtrado = filtrado[
            filtrado["area_curso"].isin(areas)
        ]
    else:
        filtrado = filtrado.iloc[0:0]

    if periodo and len(periodo) == 2:
        inicio = pd.Timestamp(periodo[0])
        fim = pd.Timestamp(periodo[1])

        filtrado = filtrado[
            filtrado["data_matricula"].between(inicio, fim)
        ]

    return filtrado #retorna somente as matrículas que atendem aos filtros


#cálculo de indicadores numéricos
def calcular_indicadores(df: pd.DataFrame) -> dict:

    if df.empty:
        return {
            "total_matriculas": 0,
            "taxa_evasao": 0,
            "media_atividades": 0
        }

    return {
        "total_matriculas": len(df), #retorna quantidade total de matrículas
        "taxa_evasao": df["evadiu"].mean(), #retorna taxa de evasão
        "media_atividades": df["num_atividades_entregues"].mean() #média de atividades entregues
    }


#criação da tabela de estatísticas agregadas
def criar_tabela_agregada(
    df: pd.DataFrame,
    dimensao: str = "area_curso"
) -> pd.DataFrame:

    colunas = [
        dimensao,
        "n_matriculas",
        "taxa_evasao",
        "idade_media",
        "mensalidade_media",
        "tempo_medio_plataforma"
    ]

    if df.empty:
        return pd.DataFrame(columns=colunas)

    tabela = (
        df.groupby(dimensao, observed=True)
        .agg(
            n_matriculas=("id_matricula", "size"),
            taxa_evasao=("evadiu", "mean"),
            idade_media=("idade", "mean"),
            mensalidade_media=("valor_mensalidade", "mean"),
            tempo_medio_plataforma=("tempo_plataforma_h_30d", "mean")
        )
        .reset_index()
        .sort_values("n_matriculas", ascending=False)
    )

    return tabela

#comparação da evasão antes e depois da tutoria
def calcular_comparacao_tutoria(df):
    """
    Retorna matrículas, evasões e taxa de evasão
    antes e depois da implantação da tutoria.
    """
    if df.empty:
        return pd.DataFrame(columns=[
            "periodo_tutoria",
            "matriculas",
            "evasoes",
            "taxa_evasao"
        ])

    resultado = (
        df.groupby("periodo_tutoria")
        .agg(
            matriculas=("evadiu", "count"),
            evasoes=("evadiu", "sum"),
            taxa_evasao=("evadiu", "mean")
        )
        .reindex(["Antes", "Depois"])
        .dropna(subset=["matriculas"])
        .reset_index()
    )

    return resultado

#evolução mensal da evasão
def calcular_evolucao_mensal(df):
    """
    Retorna a quantidade de matrículas e a taxa
    de evasão para cada mês.
    """
    if df.empty:
        return pd.DataFrame(columns=[
            "mes",
            "matriculas",
            "evasoes",
            "taxa_evasao"
        ])

    resultado = (
        df.groupby("mes")
        .agg(
            matriculas=("evadiu", "count"),
            evasoes=("evadiu", "sum"),
            taxa_evasao=("evadiu", "mean")
        )
        .reset_index()
        .sort_values("mes")
    )

    return resultado