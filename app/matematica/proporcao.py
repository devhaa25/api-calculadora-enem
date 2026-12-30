"""Divisão em partes proporcionais."""

from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import exato, numero, para_float
from app.comum.modelos import ErroCalculo, Lista, Numero, Resposta
from app.comum.validacao import exigir_positivos
from app.matematica.texto import conferir_nome, fracao, par_exato

n = numero


def resolver_divisao_proporcional(
    total: Numero,
    pesos: Lista,
    nomes: Annotated[list[Annotated[str, Field(min_length=1, max_length=12)]], Field(max_length=20, description="Nome de cada parte, como a, b e c")],
    tipo: Literal["direta", "inversa"] = "direta",
) -> Resposta:
    exigir_positivos(total=total)
    if len(pesos) < 2 or any(p < 1e-12 for p in pesos):
        raise ErroCalculo("Informe ao menos dois números, todos maiores que zero.")
    if len(nomes) != len(pesos) or len(set(nomes)) != len(nomes):
        raise ErroCalculo("Dê um nome diferente para cada parte.")
    for nome in nomes:
        conferir_nome(nome)
    direta = tipo == "direta"
    usados = [fracao(p) if direta else 1 / fracao(p) for p in pesos]
    soma = sum(usados)
    k = fracao(total) / soma
    partes = [k * u for u in usados]
    # Na inversa, cada parte é dividida pelo inverso do número: a / (1/2).
    escritos = [n(p) if direta else f"(1/{n(p)})" for p in pesos]
    fracoes = [f"{nome} / {e}" for nome, e in zip(nomes, escritos)]
    soma_dos_nomes = " + ".join(nomes)
    parcelas = " + ".join(e.strip("()") for e in escritos)
    return Resposta(
        materia="matematica", titulo=f"Divisão {tipo}mente proporcional",
        resultado="; ".join(f"{nome} = {exato(x)}" for nome, x in zip(nomes, partes)),
        formula="a + b + … = total; " + (
            "a / n₁ = b / n₂ = … = total / (n₁ + n₂ + …)" if direta
            else "a / (1 / n₁) = b / (1 / n₂) = … = total / (1 / n₁ + 1 / n₂ + …)"
        ),
        dados={"total": n(total), "números": "; ".join(map(n, pesos))},
        passos=[
            f"{soma_dos_nomes} = {n(total)}",
            f"{' = '.join(fracoes)} = ({soma_dos_nomes}) / ({parcelas}) = {n(total)} / {par_exato(soma)} = {exato(k)}",
            *(f"{f} = {exato(k)} ⇒ {nome} = {e}·{par_exato(k)} ⇒ {nome} = {exato(x)}"
              for f, nome, e, x in zip(fracoes, nomes, escritos, partes)),
            f"Conferindo a soma: {' + '.join(map(exato, partes))} = {n(total)}",
        ],
        explicacao=(
            "Todas as frações têm o mesmo valor, a constante de proporcionalidade. "
            + ("Use a direta, por exemplo, para dividir o lucro conforme o que cada sócio investiu." if direta
               else "Na inversa, cada número é trocado pelo seu inverso, como em um prêmio dividido conforme as faltas.")
        ),
        valores={"k": para_float(k), "partes": [para_float(x) for x in partes]},
    )
