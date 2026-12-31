"""Escrita de números exatos, polinômios e raízes nos passos de Matemática."""

from fractions import Fraction
from math import isqrt, pi, sqrt

from app.comum.formato import exato, numero, para_float
from app.comum.modelos import ErroCalculo

SOBRESCRITOS = {2: "²", 3: "³"}


def fracao(x: float) -> Fraction:
    """Valor exato do que foi digitado: 0,1 vira 1/10, e 1/3, que a tela envia como 0,3333333333333333, volta a ser 1/3."""
    exata = Fraction(str(x))
    if exata.denominator <= 10**6:
        return exata
    simples = exata.limit_denominator(1000)
    return simples if float(simples) == float(x) else exata


def conferir_nome(nome: str) -> None:
    """Nome que o aluno dá a um valor procurado: x, oi, dias."""
    if not (nome[:1].isalpha() and nome.isalnum()):
        raise ErroCalculo("O nome da variável deve começar com uma letra e ter só letras e números, como x ou dias.")


def em_pi(valor: float) -> str:
    """Múltiplo de π: 45π, 4/3·π. Se o número que multiplica π não for exato, ele vem em decimal."""
    vezes = valor / pi
    exata = Fraction(vezes).limit_denominator(1000)
    if abs(exata - Fraction(vezes)) > abs(vezes) * 1e-12:
        texto = numero(vezes)
    elif exata == 1:
        return "π"
    else:
        texto = exato(exata)
    return f"{texto}·π" if "/" in texto or "^" in texto else f"{texto}π"


def par_exato(x: Fraction) -> str:
    """Como exato(), com parênteses nos negativos e nas frações."""
    texto = exato(x)
    return f"({texto})" if x < 0 or "/" in texto else texto


def potencia(base: str, expoente: int) -> str:
    if expoente == 0:
        return ""
    if expoente == 1:
        return base
    return base + SOBRESCRITOS.get(expoente, f"^{expoente}")


def soma(termos: list[tuple[Fraction, str]]) -> str:
    """Junta (coeficiente, parte literal): [(1, 'x²'), (-3, 'x'), (2, '')] vira 'x² - 3x + 2'."""
    texto = ""
    for coeficiente, letra in termos:
        if coeficiente == 0:
            continue
        modulo = exato(abs(coeficiente))
        if letra:
            modulo = "" if abs(coeficiente) == 1 else f"({modulo})" if "/" in modulo else modulo
        if texto:
            texto += " - " if coeficiente < 0 else " + "
        elif coeficiente < 0:
            texto = "-"
        texto += modulo + letra
    return texto or "0"


def polinomio(coeficientes: list[Fraction], letra: str = "x") -> str:
    """Os coeficientes vão do maior grau para o menor."""
    grau = len(coeficientes) - 1
    return soma([(c, potencia(letra, grau - i)) for i, c in enumerate(coeficientes)])


def raiz_exata(x: Fraction) -> Fraction | None:
    """Raiz quadrada quando ela é racional, como √(9/4) = 3/2."""
    cima, baixo = isqrt(x.numerator), isqrt(x.denominator)
    return Fraction(cima, baixo) if cima**2 == x.numerator and baixo**2 == x.denominator else None


def raiz_simplificada(x: Fraction) -> str:
    """√x sem quadrados dentro da raiz: √12 vira 2√3, e √(1/2), √2 / 2."""
    # √(a/b) = √(a·b) / b
    dentro, fora, fator = x.numerator * x.denominator, 1, 2
    while fator * fator <= dentro:
        while dentro % fator**2 == 0:
            dentro //= fator**2
            fora *= fator
        fator += 1
    k = Fraction(fora, x.denominator)
    if dentro == 1:
        return exato(k)
    cima = f"{'' if k.numerator == 1 else k.numerator}√{dentro}"
    return cima if k.denominator == 1 else f"{cima} / {k.denominator}"


def raiz(x: Fraction) -> tuple[float, str]:
    """Valor de √x e o texto dele."""
    certa = raiz_exata(x)
    valor = sqrt(para_float(x)) if certa is None else para_float(certa)
    return valor, numero(valor) if certa is None else exato(certa)


def raizes_segundo_grau(a: Fraction, b: Fraction, delta: Fraction) -> list[tuple[float, str]]:
    """Raízes em ordem crescente, com o texto de cada uma. Exige Δ > 0."""
    certa = raiz_exata(delta)
    if certa is not None:
        exatas = sorted(((-b - certa) / (2 * a), (-b + certa) / (2 * a)))
        return [(para_float(x), exato(x)) for x in exatas]
    # Soma números de mesmo sinal para não perder precisão; a outra raiz vem do produto c/a.
    c = (b * b - delta) / (4 * a)
    q = -(float(b) + (1 if b >= 0 else -1) * sqrt(para_float(delta))) / 2
    return [(x, numero(x)) for x in sorted((q / float(a), float(c) / q))]
