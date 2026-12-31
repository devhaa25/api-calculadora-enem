"""Formatação de números no padrão brasileiro."""

from fractions import Fraction
from math import floor, log10

from app.comum.modelos import ErroCalculo


def numero(x: float) -> str:
    """Formata com vírgula decimal e pelo menos 6 algarismos significativos, sem zeros à direita."""
    # Um float acima de 1e12 pode cair em um inteiro só por arredondamento; em int e Fraction, o valor é exato.
    limite = 1e12 if isinstance(x, float) else 1e15
    original, x = x, float(x)
    if x == 0:
        return "0"
    # Inteiros grandes que perderiam algarismos (137846528820) são escritos por completo. 9·10^9 continua assim.
    if 1e9 <= abs(x) < limite and original == int(original) and float(f"{x:.5e}") != original:
        return str(int(original))
    if not 1e-4 <= abs(x) < 1e9:
        mantissa, expoente = f"{x:.5e}".split("e")
        mantissa = mantissa.rstrip("0").rstrip(".").replace(".", ",")
        return f"{mantissa}·10^{int(expoente)}"
    # Nos números grandes, 3 casas: a tela arredonda para 2 e assim sabe quando avisar.
    casas = max(3, 5 - floor(log10(abs(x))))
    texto = f"{x:.{casas}f}"
    if "." in texto:
        texto = texto.rstrip("0").rstrip(".")
    return texto.replace(".", ",")


def par(x: float) -> str:
    """Como numero(), com parênteses nos negativos para uso em contas."""
    return f"({numero(x)})" if x < 0 else numero(x)


def agrupado(x: float) -> str:
    """Como par(), mas também com parênteses nas potências de 10: 12 / (2·10^-5) e (3·10^-6)²."""
    texto = numero(x)
    return f"({texto})" if x < 0 or "·" in texto else texto


def para_float(valor: Fraction) -> float:
    """Converte para float, recusando valores que virariam infinito ou zero."""
    try:
        convertido = float(valor)
    except OverflowError:
        convertido = 0.0
    if convertido == 0 and valor != 0:
        raise ErroCalculo("O resultado é grande ou pequeno demais para ser calculado. Use valores menores.")
    return convertido


def exato(x: Fraction) -> str:
    """Decimal quando a conta é exata (0,25) e fração quando seria dízima (1/3)."""
    x = Fraction(x)
    resto = x.denominator
    for primo in (2, 5):
        while resto % primo == 0:
            resto //= primo
    if resto == 1 or x.denominator > 1000:
        return numero(para_float(x))
    return f"{x.numerator}/{x.denominator}"


def dinheiro(x: float) -> str:
    return "R$ " + f"{x:,.2f}".translate(str.maketrans(",.", ".,"))
