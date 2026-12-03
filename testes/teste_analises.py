import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from dados import (
    carregar_dados,
    calcular_comparacao_tutoria,
    calcular_evolucao_mensal
)

df = carregar_dados()

comparacao = calcular_comparacao_tutoria(df)
mensal = calcular_evolucao_mensal(df)

print("\nCOMPARAÇÃO DA TUTORIA")
print(comparacao.to_string(index=False))

print("\nEVOLUÇÃO MENSAL")
print(mensal.to_string(index=False))

assert len(comparacao) == 2
assert len(mensal) == 42
assert comparacao["taxa_evasao"].between(0, 1).all()

print("\ntodas as análises passaram!!!")
