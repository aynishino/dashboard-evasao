import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from dados import carregar_dados

df = carregar_dados()

#comparação antes e depois da tutoria
comparacao = (
    df.groupby("periodo_tutoria")
    .agg(
        matriculas=("evadiu", "count"),
        evasoes=("evadiu", "sum"),
        taxa_evasao=("evadiu", "mean")
    )
    .reset_index()
)

comparacao["taxa_evasao"] *= 100

print("\nCOMPARAÇÃO ANTES E DEPOIS DA TUTORIA")
print(comparacao.to_string(index=False))

#evolução mensal da evasão
mensal = (
    df.groupby("mes")
    .agg(
        matriculas=("evadiu", "count"),
        taxa_evasao=("evadiu", "mean")
    )
    .reset_index()
)

mensal["taxa_evasao"] *= 100

print("\nEVOLUÇÃO MENSAL DA EVASÃO")
print(mensal.to_string(index=False))