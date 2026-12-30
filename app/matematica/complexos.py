"""Números complexos: operações e forma trigonométrica."""

from fractions import Fraction
from math import atan2, degrees
from typing import Literal

from app.comum.formato import exato, numero, para_float
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.matematica.texto import fracao, par_exato, raiz, soma


def _z(real: Fraction, imaginaria: Fraction) -> str:
    return soma([(real, ""), (imaginaria, "i")])


def resolver_operacao(
    operacao: Literal["soma", "subtracao", "multiplicacao", "divisao"], a: Numero, b: Numero, c: Numero, d: Numero
) -> Resposta:
    """z = a + b·i e w = c + d·i."""
    a, b, c, d = map(fracao, (a, b, c, d))
    z, w, p = _z(a, b), _z(c, d), par_exato
    if operacao in ("soma", "subtracao"):
        s, sinal = (1, "+") if operacao == "soma" else (-1, "-")
        re, im = a + s * c, b + s * d
        formula = f"z {sinal} w = (a {sinal} c) + (b {sinal} d)·i"
        passos = [
            f"Partes reais: {p(a)} {sinal} {p(c)} = {exato(re)}",
            f"Partes imaginárias: {p(b)} {sinal} {p(d)} = {exato(im)}",
        ]
        explicacao = "Junta-se parte real com parte real e parte imaginária com parte imaginária."
    elif operacao == "multiplicacao":
        sinal, re, im = "·", a * c - b * d, a * d + b * c
        formula = "z·w = (a·c - b·d) + (a·d + b·c)·i"
        passos = [
            f"Parte real: {p(a)}·{p(c)} - {p(b)}·{p(d)} = {exato(re)}",
            f"Parte imaginária: {p(a)}·{p(d)} + {p(b)}·{p(c)} = {exato(im)}",
        ]
        explicacao = "Aplica-se a distributiva. O sinal de menos na parte real vem de i² = -1."
    else:
        base = c * c + d * d
        if base == 0:
            raise ErroCalculo("Não é possível dividir por zero: c e d não podem ser zero ao mesmo tempo.")
        sinal, re, im = "/", (a * c + b * d) / base, (b * c - a * d) / base
        formula = "z / w = [(a + b·i)·(c - d·i)] / (c² + d²)"
        passos = [
            f"Conjugado de w: {_z(c, -d)}",
            f"Numerador: ({z})·({_z(c, -d)}) = {_z(a * c + b * d, b * c - a * d)}",
            f"Denominador: {p(c)}² + {p(d)}² = {exato(base)}",
            f"Dividindo cada parte: {_z(re, im)}",
        ]
        explicacao = "Multiplica-se em cima e embaixo pelo conjugado de w. Assim o denominador vira um número real."
    return Resposta(
        materia="matematica",
        titulo="Operações com números complexos",
        resultado=f"z {sinal} w = {_z(re, im)}" if sinal != "·" else f"z·w = {_z(re, im)}",
        formula=formula,
        dados={"z": z, "w": w},
        passos=passos,
        explicacao=explicacao,
        valores={"real": para_float(re), "imaginaria": para_float(im)},
    )


def resolver_trigonometrica(a: Numero, b: Numero) -> Resposta:
    if a == b == 0:
        raise ErroCalculo("O número zero não tem argumento. Informe a ou b diferente de zero.")
    fa, fb = fracao(a), fracao(b)
    p = par_exato
    r2 = fa**2 + fb**2
    r, texto_r = raiz(r2)
    # Nos eixos e nas diagonais o ângulo é exato, sem erro de arredondamento.
    angulo = round(degrees(atan2(b, a)) % 360, 10) % 360
    g = f"{numero(angulo)}°"
    return Resposta(
        materia="matematica",
        titulo="Módulo e forma trigonométrica",
        resultado=f"|z| = {texto_r}; θ = {g}; z = {f'({texto_r})' if '/' in texto_r else texto_r}·(cos {g} + i·sen {g})",
        formula="|z| = √(a² + b²); z = |z|·(cos θ + i·sen θ)",
        dados={"z": _z(fa, fb)},
        passos=[
            f"|z| = √({p(fa)}² + {p(fb)}²) = √{p(r2)} = {texto_r}",
            f"cos θ = a / (|z|) = {numero(a)} / {numero(r)} = {numero(a / r)}",
            f"sen θ = b / (|z|) = {numero(b)} / {numero(r)} = {numero(b / r)}",
            f"O ângulo com esse cosseno e esse seno é θ = {g}",
            f"Conjugado: {_z(fa, -fb)}",
        ],
        explicacao="No plano de Argand-Gauss, z é o ponto (a; b). O módulo é a distância até a origem e o argumento é o ângulo com o eixo real, medido no sentido anti-horário.",
        valores={"modulo": r, "argumento": angulo},
    )
