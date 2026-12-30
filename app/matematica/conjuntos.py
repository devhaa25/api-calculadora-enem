"""Operações com conjuntos numéricos e problemas de diagrama de Venn."""

from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Lista, Resposta

Quantidade = Annotated[int, Field(ge=0, le=10**12)]


def _texto(conjunto: set[float]) -> str:
    return "{" + "; ".join(numero(v) for v in sorted(conjunto)) + "}" if conjunto else "∅"


def resolver_operacoes(a: Lista, b: Lista) -> Resposta:
    ca, cb = set(a), set(b)
    uniao, comum, so_a, so_b = ca | cb, ca & cb, ca - cb, cb - ca
    if ca == cb:
        relacao = "A e B são iguais."
    elif ca < cb:
        relacao = "Todo elemento de A está em B: A é subconjunto de B (A ⊂ B)."
    elif cb < ca:
        relacao = "Todo elemento de B está em A: B é subconjunto de A (B ⊂ A)."
    elif not comum:
        relacao = "A e B não têm elementos em comum: são conjuntos disjuntos."
    else:
        relacao = "A e B têm elementos em comum, mas nenhum contém o outro."
    return Resposta(
        materia="matematica",
        titulo="Operações com conjuntos",
        resultado=f"A ∪ B = {_texto(uniao)}; A ∩ B = {_texto(comum)}; A - B = {_texto(so_a)}; B - A = {_texto(so_b)}",
        formula="n(A ∪ B) = n(A) + n(B) - n(A ∩ B)",
        dados={"A": _texto(ca), "B": _texto(cb)},
        passos=[
            f"Interseção, o que está nos dois: A ∩ B = {_texto(comum)}",
            f"União, o que está em pelo menos um: A ∪ B = {_texto(uniao)}",
            f"Diferença, o que está só em A: A - B = {_texto(so_a)}",
            f"Diferença, o que está só em B: B - A = {_texto(so_b)}",
            f"Conferindo: n(A ∪ B) = {len(ca)} + {len(cb)} - {len(comum)} = {len(uniao)}",
        ],
        explicacao=f"{relacao} Em um conjunto, elementos repetidos contam uma vez só.",
        valores={
            "uniao": sorted(uniao), "intersecao": sorted(comum),
            "so_a": sorted(so_a), "so_b": sorted(so_b),
        },
    )


def resolver_venn(
    conjuntos: Literal["dois", "tres"],
    a: Quantidade,
    b: Quantidade,
    ab: Quantidade,
    c: Quantidade | None = None,
    ac: Quantidade | None = None,
    bc: Quantidade | None = None,
    abc: Quantidade | None = None,
    total: Quantidade | None = None,
) -> Resposta:
    """a, b e c são os totais de cada conjunto; ab, ac e bc incluem quem está nos três."""
    dados = {"n(A)": a, "n(B)": b, "n(A ∩ B)": ab}
    if conjuntos == "dois":
        regioes = {"só A": a - ab, "só B": b - ab, "A e B": ab}
        formula = "n(A ∪ B) = n(A) + n(B) - n(A ∩ B)"
        passos = [f"Só A: {a} - {ab} = {a - ab}", f"Só B: {b} - {ab} = {b - ab}"]
        uniao = a + b - ab
        conta = f"n(A ∪ B) = {a} + {b} - {ab} = {uniao}"
    else:
        if None in (c, ac, bc, abc):
            raise ErroCalculo("Com três conjuntos, informe também C, A ∩ C, B ∩ C e A ∩ B ∩ C.")
        dados |= {"n(C)": c, "n(A ∩ C)": ac, "n(B ∩ C)": bc, "n(A ∩ B ∩ C)": abc}
        regioes = {
            "só A": a - ab - ac + abc, "só B": b - ab - bc + abc, "só C": c - ac - bc + abc,
            "só A e B": ab - abc, "só A e C": ac - abc, "só B e C": bc - abc, "A, B e C": abc,
        }
        formula = "n(A ∪ B ∪ C) = n(A) + n(B) + n(C) - n(A ∩ B) - n(A ∩ C) - n(B ∩ C) + n(A ∩ B ∩ C)"
        passos = [
            f"Comece pelo centro: {abc} nos três conjuntos",
            f"Só A e B: {ab} - {abc} = {ab - abc}",
            f"Só A e C: {ac} - {abc} = {ac - abc}",
            f"Só B e C: {bc} - {abc} = {bc - abc}",
            f"Só A: {a} - {ab - abc} - {ac - abc} - {abc} = {regioes['só A']}",
            f"Só B: {b} - {ab - abc} - {bc - abc} - {abc} = {regioes['só B']}",
            f"Só C: {c} - {ac - abc} - {bc - abc} - {abc} = {regioes['só C']}",
        ]
        uniao = a + b + c - ab - ac - bc + abc
        conta = f"n(A ∪ B ∪ C) = {a} + {b} + {c} - {ab} - {ac} - {bc} + {abc} = {uniao}"
    negativa = next((nome for nome, qtd in regioes.items() if qtd < 0), None)
    if negativa:
        raise ErroCalculo(
            f"Os dados se contradizem: a região '{negativa}' ficaria negativa. "
            "Lembre que o total de cada conjunto inclui quem também está nos outros."
        )
    passos.append(conta)
    resultado = f"Pelo menos um: {uniao}"
    valores = {"regioes": regioes, "uniao": uniao}
    if total is not None:
        if total < uniao:
            raise ErroCalculo(f"O total não pode ser menor que a união dos conjuntos, que é {uniao}.")
        dados["total"] = total
        passos.append(f"Nenhum: {total} - {uniao} = {total - uniao}")
        resultado += f"; nenhum: {total - uniao}"
        valores["nenhum"] = total - uniao
    return Resposta(
        materia="matematica",
        titulo="Diagrama de Venn",
        resultado=resultado + "; " + "; ".join(f"{nome}: {qtd}" for nome, qtd in regioes.items()),
        formula=formula,
        dados={k: str(v) for k, v in dados.items()},
        passos=passos,
        explicacao=(
            "Quem está em mais de um conjunto foi contado mais de uma vez, por isso a interseção é descontada. "
            "No diagrama, preencha de dentro para fora: primeiro a interseção, depois o que sobra em cada conjunto."
        ),
        valores=valores,
    )
