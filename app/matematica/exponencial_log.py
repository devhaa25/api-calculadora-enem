"""Logaritmo e equação exponencial."""

from fractions import Fraction
from math import log

from app.comum.formato import numero, par, para_float
from app.comum.modelos import ErroCalculo, Resposta
from app.matematica.texto import fracao


def _validar_base(base: float) -> None:
    if base <= 0 or base == 1:
        raise ErroCalculo("A base deve ser maior que zero e diferente de 1.")


def _log(valor: Fraction, base: float) -> float:
    x = log(para_float(valor)) / log(base)
    k = round(x)
    # Prefere o inteiro exato: em float, log de 125 na base 5 daria 3,0000000000000004.
    if abs(k) <= 1000 and fracao(base) ** k == valor:
        return float(k)
    return x


def resolver_logaritmo(logaritmando: float, base: float = 10) -> Resposta:
    _validar_base(base)
    if logaritmando <= 0:
        raise ErroCalculo("O logaritmando deve ser maior que zero.")
    x = _log(fracao(logaritmando), base)
    n, b = numero(logaritmando), numero(base)
    return Resposta(
        materia="matematica",
        titulo="Logaritmo",
        resultado=f"log de {n} na base {b} = {numero(x)}",
        formula="log_b(a) = x ⇔ b^x = a",
        dados={"logaritmando": n, "base": b},
        passos=[
            f"Procuramos x tal que {b}^x = {n}",
            f"Mudança para a base 10: x = log({n}) / log({b})",
            f"x = {numero(log(logaritmando, 10))} / {par(log(base, 10))} = {numero(x)}",
        ],
        explicacao="Use para descobrir um expoente desconhecido. Quando a base não aparece escrita, ela é 10.",
        valores={"logaritmo": x},
    )


def resolver_exponencial(a: float, b: float, c: float) -> Resposta:
    """Resolve a·b^x = c."""
    _validar_base(b)
    if a == 0:
        raise ErroCalculo("O coeficiente 'a' não pode ser zero.")
    quociente = fracao(c) / fracao(a)
    if quociente <= 0:
        raise ErroCalculo("Não há solução real: uma potência de base positiva é sempre maior que zero.")
    x = _log(quociente, b)
    q = numero(para_float(quociente))
    return Resposta(
        materia="matematica",
        titulo="Equação exponencial",
        resultado=f"x = {numero(x)}",
        formula="a·b^x = c ⇒ x = log(c / a) / log(b)",
        dados={"a": numero(a), "b": numero(b), "c": numero(c)},
        passos=[
            f"{numero(a)}·{numero(b)}^x = {numero(c)}",
            f"Isolando a potência: {numero(b)}^x = {numero(c)} / {par(a)} = {q}",
            f"Aplicando logaritmo: x = log({q}) / log({numero(b)}) = {numero(x)}",
        ],
        explicacao=(
            "Quando os dois lados podem ser escritos na mesma base, basta igualar os expoentes. "
            "Nos outros casos, usa-se o logaritmo para isolar x."
        ),
        valores={"x": x},
    )
