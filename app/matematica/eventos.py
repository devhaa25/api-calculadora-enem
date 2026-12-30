"""Probabilidade da união, da interseção e condicional."""

from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import exato, numero, para_float
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.matematica.texto import fracao

Chance = Annotated[Numero, Field(description="De 0 a 1")]


def resolver(
    tipo: Literal["uniao", "independentes", "condicional"],
    p_a: Chance | None = None,
    p_b: Chance | None = None,
    p_ab: Chance | None = None,
) -> Resposta:
    informados = {"P(A)": p_a, "P(B)": p_b, "P(A ∩ B)": p_ab}
    precisa = {"uniao": ["P(A)", "P(B)", "P(A ∩ B)"], "independentes": ["P(A)", "P(B)"], "condicional": ["P(B)", "P(A ∩ B)"]}[tipo]
    if any(informados[nome] is None for nome in precisa):
        raise ErroCalculo(f"Informe {', '.join(precisa[:-1])} e {precisa[-1]}.")
    if any(not 0 <= informados[nome] <= 1 for nome in precisa):
        raise ErroCalculo("As probabilidades vão de 0 a 1. Para porcentagens, divida por 100.")
    a, b, ab = (None if v is None else fracao(v) for v in (p_a, p_b, p_ab))
    if tipo != "independentes" and (ab > b or tipo == "uniao" and ab > a):
        raise ErroCalculo("P(A ∩ B) não pode ser maior que P(A) nem que P(B): os dois juntos ocorrem menos que cada um.")

    if tipo == "uniao":
        p = a + b - ab
        if p > 1:
            raise ErroCalculo("P(A ∪ B) passaria de 1. Confira os valores, principalmente P(A ∩ B).")
        nome, titulo = "P(A ∪ B)", "Probabilidade da união"
        formula = "P(A ∪ B) = P(A) + P(B) - P(A ∩ B)"
        conta = f"{exato(a)} + {exato(b)} - {exato(ab)}"
        explicacao = (
            "É a chance de ocorrer A, B ou os dois. A interseção é descontada porque foi contada duas vezes. "
            "Se A e B não podem ocorrer juntos, use P(A ∩ B) = 0."
        )
    elif tipo == "independentes":
        p = a * b
        nome, titulo = "P(A ∩ B)", "Eventos independentes"
        formula = "P(A ∩ B) = P(A)·P(B)"
        conta = f"{exato(a)}·{exato(b)}"
        explicacao = "É a chance de ocorrerem os dois. Só se multiplica direto quando um evento não altera a chance do outro, como em dois lançamentos de moeda."
    else:
        if b == 0:
            raise ErroCalculo("P(B) não pode ser zero: não dá para supor que B ocorreu se ele é impossível.")
        p = ab / b
        nome, titulo = "P(A|B)", "Probabilidade condicional"
        formula = "P(A|B) = P(A ∩ B) / P(B)"
        conta = f"{numero(p_ab)} / {numero(p_b)}"
        explicacao = "É a chance de A sabendo que B ocorreu. Os casos possíveis passam a ser só os de B, por isso se divide por P(B)."
    return Resposta(
        materia="matematica",
        titulo=titulo,
        resultado=f"{nome} = {exato(p)} = {numero(p * 100)}%",
        formula=formula,
        dados={nome_dado: numero(informados[nome_dado]) for nome_dado in precisa},
        passos=[formula, f"{nome} = {conta} = {exato(p)}", f"Em porcentagem: {numero(p * 100)}%"],
        explicacao=explicacao,
        valores={"probabilidade": para_float(p)},
    )
