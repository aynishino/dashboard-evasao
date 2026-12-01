
import pandas as pd
from pathlib import Path

caminho = Path(__file__).parent.parent / "dados" / "evasao_ead.csv"

df = pd.read_csv(caminho)

print("DIMENSÕES")
print(df.shape)

print("\nCOLUNAS")
print(df.dtypes)

print("\nVALORES DAS CATEGORIAS")
for coluna in [
    "area_curso",
    "modalidade_ingresso",
    "turno_preferencial",
    "possui_bolsa",
    "evadiu"
]:
    print(f"\n{coluna}:")
    print(df[coluna].value_counts(dropna=False))

print("\nVERIFICAÇÕES")
print("Duplicatas:", df.duplicated().sum())
print("Valores ausentes:", df.isna().sum().sum())

print(
    "Notas com zero atividades:",
    df.loc[
        df["num_atividades_entregues"] == 0,
        "nota_media_atividades"
    ].notna().sum()
)

print(
    "Alunos com mais de 100 horas:",
    (df["tempo_plataforma_h_30d"] > 100).sum()
)

print("\nPERÍODO")
print(df["data_matricula"].min(), "até", df["data_matricula"].max())
