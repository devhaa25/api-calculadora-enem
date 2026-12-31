"""Leitura de fórmulas químicas, como Ca(OH)2 e CuSO4·5H2O."""

import json
import re
from collections import Counter
from pathlib import Path

from app.comum.modelos import ErroCalculo

_ARQUIVO = Path(__file__).parent.parent / "dados" / "massas_atomicas.json"
MASSAS: dict[str, float] = json.loads(_ARQUIVO.read_text(encoding="utf-8"))

_SUBSCRITOS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
_TOKEN = re.compile(r"([A-Z][a-z]?)|([()])|([0-9]+)")


def _contar_parte(parte: str) -> Counter:
    pilha = [Counter()]
    ultimo: Counter | None = None  # grupo que um índice numérico multiplicaria
    pos = 0
    while pos < len(parte):
        token = _TOKEN.match(parte, pos)
        if not token:
            raise ErroCalculo(f"Não entendi '{parte[pos]}' na fórmula. Use maiúsculas e minúsculas como em NaCl.")
        pos = token.end()
        elemento, parentese, indice = token.groups()
        if elemento:
            if elemento not in MASSAS:
                raise ErroCalculo(f"O elemento '{elemento}' não existe na tabela periódica.")
            ultimo = Counter({elemento: 1})
            pilha[-1].update(ultimo)
        elif parentese == "(":
            pilha.append(Counter())
            ultimo = None
        elif parentese == ")":
            if len(pilha) == 1 or not pilha[-1]:
                raise ErroCalculo("Os parênteses da fórmula estão incorretos.")
            ultimo = pilha.pop()
            pilha[-1].update(ultimo)
        else:
            if ultimo is None or int(indice) == 0:
                raise ErroCalculo(f"O número {indice} está em uma posição inválida na fórmula.")
            for simbolo, quantidade in ultimo.items():
                pilha[-1][simbolo] += quantidade * (int(indice) - 1)
            ultimo = None
    if len(pilha) != 1:
        raise ErroCalculo("Falta fechar um parêntese na fórmula.")
    return pilha[0]


def indice(texto: str | int) -> str:
    """Algarismos pequenos e abaixo da linha: SO4 vira SO₄."""
    return str(texto).translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"))


def normalizar(formula: str) -> str:
    """Remove espaços, troca H₂O por H2O e usa '·' como ponto de hidratação."""
    return "".join(formula.split()).translate(_SUBSCRITOS).replace(".", "·")


def contar_atomos(formula: str) -> dict[str, int]:
    """Conta os átomos de cada elemento. O ponto separa a água de hidratação."""
    total: Counter = Counter()
    for i, parte in enumerate(normalizar(formula).split("·")):
        coeficiente = re.match(r"[0-9]*", parte).group()
        if i == 0 and coeficiente:
            raise ErroCalculo("Escreva a fórmula sem o coeficiente: H2O em vez de 2H2O.")
        parte = parte[len(coeficiente):]
        if not parte or coeficiente and int(coeficiente) == 0:
            raise ErroCalculo("A fórmula está vazia ou incompleta.")
        for simbolo, quantidade in _contar_parte(parte).items():
            total[simbolo] += quantidade * int(coeficiente or 1)
    return dict(total)


def calcular_massa_molar(formula: str) -> float:
    return sum(n * MASSAS[s] for s, n in contar_atomos(formula).items())
