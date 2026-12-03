import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import pandas as pd
from dados import carregar_dados, aplicar_filtros

#carrega os dados
df = carregar_dados()

#teste 1 - filtrar apenas tecnologia
df_tecnologia = aplicar_filtros(
    df,
    ["Tecnologia"],
    (pd.Timestamp("2022-01-01"), pd.Timestamp("2025-06-30"))
)

print("\nTESTE 1 — Área Tecnologia")
print("Total de matrículas:", len(df_tecnologia))
print("Áreas encontradas:", df_tecnologia["area_curso"].unique())

#teste 2 - filtrar por período
df_periodo = aplicar_filtros(
    df,
    ["Tecnologia"],
    (pd.Timestamp("2024-01-01"), pd.Timestamp("2024-12-31"))
)

print("\nTESTE 2 — Tecnologia em 2024")
print("Total de matrículas:", len(df_periodo))
print("Data inicial:", df_periodo["data_matricula"].min())
print("Data final:", df_periodo["data_matricula"].max())

#verificações
assert (df_tecnologia["area_curso"] == "Tecnologia").all()
assert len(df_tecnologia) == 14898
assert (df_periodo["data_matricula"] >= "2024-01-01").all()
assert (df_periodo["data_matricula"] <= "2024-12-31").all()

print("\ntodos os testes passaram!!!")