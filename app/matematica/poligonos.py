"""Polígonos regulares e setor circular."""

from fractions import Fraction
from math import pi, tan
from typing import Annotated

from pydantic import Field

from app.comum.formato import exato, numero
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.comum.validacao import exigir_positivos
from app.matematica.texto import em_pi, fracao

NOMES = {
    5: "Pentágono", 6: "Hexágono", 7: "Heptágono", 8: "Octógono",
    9: "Eneágono", 10: "Decágono", 11: "Undecágono", 12: "Dodecágono", 15: "Pentadecágono", 20: "Icoságono",
}


def _nome(n: int) -> str:
    if n == 3:
        return "Triângulo equilátero"
    if n == 4:
        return "Quadrado"
    return f"{NOMES[n]} regular" if n in NOMES else f"Polígono regular de {n} lados"


def resolver_poligono(n: Annotated[int, Field(ge=3, le=1000)], lado: Numero | None = None) -> Resposta:
    if not 3 <= n <= 1000:
        raise ErroCalculo("O número de lados deve ser um inteiro de 3 a 1000.")
    soma = 180 * (n - 2)
    interno, externo = Fraction(soma, n), Fraction(360, n)
    diagonais = n * (n - 3) // 2
    dados = {"n": str(n)}
    passos = [
        f"Soma dos ângulos internos: S = 180°·({n} - 2) = {soma}°",
        f"Cada ângulo interno: {soma}° / {n} = {exato(interno)}°",
        f"Cada ângulo externo: 360° / {n} = {exato(externo)}°",
        f"Diagonais: {n}·({n} - 3) / 2 = {diagonais}",
    ]
    resultado = f"Soma dos ângulos internos: S = {soma}°; ângulo interno = {exato(interno)}°; ângulo externo = {exato(externo)}°; {diagonais} diagonais"
    valores = {"soma": soma, "interno": float(interno), "externo": float(externo), "diagonais": diagonais}
    if lado is not None:
        exigir_positivos(lado=lado)
        apotema = lado / (2 * tan(pi / n))
        perimetro, area = n * lado, n * lado * apotema / 2
        dados["lado"] = numero(lado)
        passos += [
            f"Perímetro: {n}·{numero(lado)} = {numero(perimetro)} u",
            f"Apótema, do centro ao meio do lado: {numero(lado)} / [2·tg ({exato(Fraction(180, n))}°)] = {numero(apotema)} u",
            f"Área: perímetro·apótema / 2 = {numero(perimetro)}·{numero(apotema)} / 2 = {numero(area)} u²",
        ]
        resultado += f"; perímetro = {numero(perimetro)} u; área = {numero(area)} u²"
        valores |= {"perimetro": perimetro, "apotema": apotema, "area": area}
    return Resposta(
        materia="matematica",
        titulo=_nome(n),
        resultado=resultado,
        formula="S = 180°·(n - 2); diagonais = n·(n - 3) / 2",
        dados=dados,
        passos=passos,
        explicacao=(
            "As diagonais que saem de um vértice dividem o polígono em n - 2 triângulos, e cada um soma 180°. "
            "A soma e o número de diagonais valem para qualquer polígono convexo; os ângulos iguais, só para o regular."
        ),
        valores=valores,
    )


def resolver_setor(raio: Numero, angulo: Numero) -> Resposta:
    exigir_positivos(raio=raio)
    if not 0 < angulo <= 360:
        raise ErroCalculo("O ângulo deve ser maior que 0° e no máximo 360°.")
    parte = fracao(angulo) / 360
    arco, area = float(parte) * 2 * pi * raio, float(parte) * pi * raio**2
    r, g = numero(raio), numero(angulo)
    return Resposta(
        materia="matematica",
        titulo="Setor circular",
        resultado=f"Área = {em_pi(area)} u²; arco = {em_pi(arco)} u",
        resultado_decimal=f"Área = {numero(area)} u²; arco = {numero(arco)} u",
        formula="Área = θ·π·r² / 360°; arco = θ·2·π·r / 360°",
        dados={"r": r, "θ": f"{g}°"},
        passos=[
            f"Parte da volta completa: {g} / 360 = {exato(parte)}",
            f"Área = {g}·π·{r}² / 360 = {em_pi(area)} u² ≈ {numero(area)} u²",
            f"Arco = {g}·2·π·{r} / 360 = {em_pi(arco)} u ≈ {numero(arco)} u",
            f"Perímetro do setor: arco + 2·r = {em_pi(arco)} + 2·{r} ≈ {numero(arco + 2 * raio)} u",
        ],
        explicacao="A área e o arco são proporcionais ao ângulo: é uma regra de três com a volta de 360°. A letra u representa a unidade usada no raio.",
        valores={"area": area, "arco": arco, "perimetro": arco + 2 * raio},
    )
