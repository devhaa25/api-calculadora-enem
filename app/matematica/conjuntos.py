"""Operações com conjuntos numéricos, mostradas em um diagrama de Venn."""

from itertools import combinations
from typing import Annotated

from pydantic import Field

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Lista, Resposta


LETRAS = "ABCDEF"


def _texto(conjunto) -> str:
    if not conjunto:
        return "∅"
    escritos = [numero(v) for v in sorted(conjunto)]
    # Com decimais, a vírgula já está ocupada: {0,5; 1}.
    separador = "; " if any("," in e for e in escritos) else ", "
    return "{" + separador.join(escritos) + "}"


def resolver(conjuntos: Annotated[list[Lista], Field(min_length=2, max_length=len(LETRAS))]) -> Resposta:
    """Conjuntos dados pelos elementos, chamados de A, B, C… na ordem."""
    if not 2 <= len(conjuntos) <= len(LETRAS):
        raise ErroCalculo(f"Informe de 2 a {len(LETRAS)} conjuntos.")
    todos = {letra: set(c) for letra, c in zip(LETRAS, conjuntos)}
    nomes = list(todos)
    uniao, comum = set.union(*todos.values()), set.intersection(*todos.values())
    regioes: dict[str, list[float]] = {}
    for elemento in sorted(uniao):
        regioes.setdefault("".join(n for n in nomes if elemento in todos[n]), []).append(elemento)
    so = {n: regioes.get(n, []) for n in nomes}
    texto_uniao, texto_comum = " ∪ ".join(nomes), " ∩ ".join(nomes)
    dois = len(nomes) == 2

    passos = []
    if not dois:
        passos += [f"Nos dois ao mesmo tempo: {a} ∩ {b} = {_texto(todos[a] & todos[b])}" for a, b in combinations(nomes, 2)]
    passos += [
        f"Interseção, o que está {'nos dois' if dois else 'em todos'}: {texto_comum} = {_texto(comum)}",
        f"União, o que está em pelo menos um: {texto_uniao} = {_texto(uniao)}",
    ]
    if dois:
        diferencas = [("A - B", "A"), ("B - A", "B")]
        passos += [f"Diferença, o que está só em {n}: {nome} = {_texto(so[n])}" for nome, n in diferencas]
        a, b = todos.values()
        passos.append(f"Conferindo: n(A ∪ B) = {len(a)} + {len(b)} - {len(comum)} = {len(uniao)}")
        formula = "n(A ∪ B) = n(A) + n(B) - n(A ∩ B)"
        explicacao = _relacao(a, b)
    else:
        diferencas = [(f"Só em {n}", n) for n in nomes]
        passos += [f"O que está em {n} e em nenhum outro: {_texto(so[n])}" for n in nomes]
        if len(nomes) == 3:
            formula = "n(A ∪ B ∪ C) = n(A) + n(B) + n(C) - n(A ∩ B) - n(A ∩ C) - n(B ∩ C) + n(A ∩ B ∩ C)"
            pares = [len(todos[a] & todos[b]) for a, b in combinations(nomes, 2)]
            conta = " + ".join(str(len(c)) for c in todos.values()) + "".join(f" - {p}" for p in pares) + f" + {len(comum)}"
            passos.append(f"Conferindo: n(A ∪ B ∪ C) = {conta} = {len(uniao)}")
        else:
            formula = f"{texto_uniao}: o que está em pelo menos um; {texto_comum}: o que está em todos"
        explicacao = "Para preencher o diagrama, comece pelo centro, com o que está em todos, e termine pelo que está em um só."
    return Resposta(
        materia="matematica",
        titulo="Operações com conjuntos",
        resultado="; ".join([
            f"{texto_uniao} = {_texto(uniao)}", f"{texto_comum} = {_texto(comum)}",
            *(f"{nome} = {_texto(so[n])}" for nome, n in diferencas),
        ]),
        formula=formula,
        dados={n: _texto(c) for n, c in todos.items()},
        passos=passos,
        explicacao=f"{explicacao} Em um conjunto, elementos repetidos contam uma vez só.",
        valores={
            "uniao": sorted(uniao), "intersecao": sorted(comum), "so": so,
            "diagrama": {"conjuntos": nomes, "regioes": regioes}, "legenda": [["∅", "conjunto vazio, sem nenhum elemento"]],
        },
    )


def _relacao(a: set[float], b: set[float]) -> str:
    if a == b:
        return "A e B são iguais."
    if a < b:
        return "Todo elemento de A está em B: A é subconjunto de B (A ⊂ B)."
    if b < a:
        return "Todo elemento de B está em A: B é subconjunto de A (B ⊂ A)."
    if not a & b:
        return "A e B não têm elementos em comum: são conjuntos disjuntos."
    return "A e B têm elementos em comum, mas nenhum contém o outro."
