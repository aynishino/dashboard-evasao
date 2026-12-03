import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from dados import (
    carregar_dados,
    calcular_indicadores,
    criar_tabela_agregada
)

df = carregar_dados()

print("Dimensões:", df.shape)

print("\nPrimeiras linhas:")
print(df.head())

print("\nNovas colunas:")
print(df[[
    "mes",
    "periodo_tutoria",
    "situacao",
    "faixa_etaria"
]].head())

print("\nIndicadores:")
print(calcular_indicadores(df))

print("\nTabela por área:")
print(criar_tabela_agregada(df, "area_curso"))

print("\nTabela por UF:")
print(criar_tabela_agregada(df, "uf"))

print("\nNotas sem atividades:")
print(
    df.loc[
        df["num_atividades_entregues"] == 0,
        "nota_media_atividades"
    ].isna().all()
)