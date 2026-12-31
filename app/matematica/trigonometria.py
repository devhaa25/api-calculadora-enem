"""Ciclo trigonométrico e funções seno e cosseno."""

from fractions import Fraction
from math import floor, pi, radians, sin
from typing import Literal

from app.comum.formato import exato, numero, para_float
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.matematica.texto import fracao, par_exato

NOTAVEIS = {0: "0", 30: "1/2", 45: "√2 / 2", 60: "√3 / 2", 90: "1"}
TANGENTES = {0: "0", 30: "√3 / 3", 45: "1", 60: "√3"}


def pi_texto(k: Fraction) -> str:
    """Escreve k·π como 'π / 6' ou '2π'."""
    if k == 0:
        return "0"
    if k.denominator > 1000:
        return f"{numero(para_float(k))}π"
    cima = {1: "π", -1: "-π"}.get(k.numerator, f"{k.numerator}π")
    return cima if k.denominator == 1 else f"{cima} / {k.denominator}"


def resolver_ciclo(angulo: Numero) -> Resposta:
    """Ângulo em graus, de qualquer valor."""
    ang = fracao(angulo)
    voltas = floor(ang / 360)
    principal = ang - 360 * voltas
    if principal % 90 == 0:
        lugar = f"sobre um eixo, entre quadrantes ({exato(principal)}°)"
        quadrante = None
        ref = principal % 180
        conta_ref = f"Ângulo de referência: {exato(ref)}°"
    else:
        quadrante = int(principal // 90) + 1
        lugar = f"no {quadrante}º quadrante"
        ref, conta = {
            1: (principal, f"{exato(principal)}°"),
            2: (180 - principal, f"180° - {exato(principal)}°"),
            3: (principal - 180, f"{exato(principal)}° - 180°"),
            4: (360 - principal, f"360° - {exato(principal)}°"),
        }[quadrante]
        conta_ref = f"Redução ao 1º quadrante: {conta}" + ("" if quadrante == 1 else f" = {exato(ref)}°")
    # Pelo ângulo do 1º quadrante, a conta é exata nos eixos e não perde o cosseno perto de 90°. O sinal vem do quadrante.
    s, c = sin(radians(para_float(ref))), sin(radians(para_float(90 - ref)))
    s, c = ((round(v, 15) if v > 0.001 else v) for v in (s, c))
    s, c = (-s if principal > 180 else s) + 0.0, (-c if 90 < principal < 270 else c) + 0.0
    tem_tangente = principal % 180 != 90
    t = s / c if tem_tangente else None

    def escrever(tabela: dict, chave: Fraction, valor: float) -> str:
        texto = tabela.get(chave)
        if texto is None:
            return numero(valor)
        return "-" + texto if valor < 0 else texto

    texto_s = escrever(NOTAVEIS, ref, s)
    texto_c = escrever(NOTAVEIS, 90 - ref, c)
    texto_t = escrever(TANGENTES, ref, t) if tem_tangente else "não existe"
    passos = []
    if voltas:
        passos.append(f"Descontando as voltas de 360°: {exato(ang)}° - 360°·{par_exato(Fraction(voltas))} = {exato(principal)}°")
    passos += [
        f"O ângulo está {lugar}",
        conta_ref,
        f"Em radianos: {pi_texto(ang / 180)}",
        f"Seno, no eixo vertical: {texto_s}",
        f"Cosseno, no eixo horizontal: {texto_c}",
        f"Tangente, seno dividido por cosseno: {texto_t}",
    ]
    return Resposta(
        materia="matematica",
        titulo="Ciclo trigonométrico",
        resultado=f"sen = {texto_s}; cos = {texto_c}; tg = {texto_t}; em radianos: {pi_texto(ang / 180)}",
        formula="180° = π rad; tg θ = (sen θ) / (cos θ)",
        dados={"θ": f"{exato(ang)}°"},
        passos=passos,
        explicacao=(
            "No ciclo de raio 1, o cosseno é o x do ponto e o seno é o y. Por isso o seno é positivo no 1º e no 2º quadrantes, "
            "e o cosseno, no 1º e no 4º."
            + ("" if tem_tangente else " A tangente não existe aqui porque o cosseno é zero.")
        ),
        valores={"seno": s, "cosseno": c, "tangente": t, "quadrante": quadrante, "principal": para_float(principal)},
    )


def resolver_funcao(funcao: Literal["seno", "cosseno"], a: Numero, b: Numero, c: Numero, d: Numero = 0) -> Resposta:
    """f(x) = a + b·sen(c·x + d), com x em radianos."""
    if b == 0 or c == 0:
        raise ErroCalculo("Os coeficientes b e c não podem ser zero: a função seria constante.")
    fa, fb, fc = fracao(a), fracao(b), fracao(c)
    amplitude = abs(fb)
    minimo, maximo = fa - amplitude, fa + amplitude
    periodo = 2 / abs(fc)
    nome = "sen" if funcao == "seno" else "cos"
    return Resposta(
        materia="matematica",
        titulo=f"Função {funcao}",
        resultado=f"Período = {pi_texto(periodo)}; imagem = [{exato(minimo)}; {exato(maximo)}]; amplitude = {exato(amplitude)}",
        formula=f"f(x) = a + b·{nome}(c·x + d); período = 2π / (|c|); imagem = [a - |b|; a + |b|]",
        dados={"a": exato(fa), "b": exato(fb), "c": exato(fc), "d": numero(d)},
        passos=[
            f"Período = 2π / (|c|) = 2π / {numero(abs(c))} = {pi_texto(periodo)}",
            f"Amplitude = |b| = {exato(amplitude)}",
            f"Valor mínimo: a - |b| = {exato(fa)} - {par_exato(amplitude)} = {exato(minimo)}",
            f"Valor máximo: a + |b| = {exato(fa)} + {par_exato(amplitude)} = {exato(maximo)}",
        ],
        explicacao=(
            f"O {funcao} varia de -1 a 1. O b estica esse intervalo, o a sobe ou desce o gráfico, "
            "o c muda o tempo de cada repetição e o d só desloca o gráfico para os lados."
        ),
        valores={
            "periodo": para_float(periodo) * pi, "minimo": para_float(minimo),
            "maximo": para_float(maximo), "amplitude": para_float(amplitude),
        },
    )
