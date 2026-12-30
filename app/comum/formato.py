"""Formatação de números no padrão brasileiro."""

from math import floor, log10


def numero(x: float) -> str:
    """Formata com até 6 algarismos significativos e vírgula decimal."""
    x = float(x)
    if x == 0:
        return "0"
    if not 1e-4 <= abs(x) < 1e9:
        mantissa, expoente = f"{x:.5e}".split("e")
        mantissa = mantissa.rstrip("0").rstrip(".").replace(".", ",")
        return f"{mantissa}·10^{int(expoente)}"
    casas = max(0, 5 - floor(log10(abs(x))))
    texto = f"{x:.{casas}f}"
    if "." in texto:
        texto = texto.rstrip("0").rstrip(".")
    return texto.replace(".", ",")


def par(x: float) -> str:
    """Como numero(), com parênteses nos negativos para uso em contas."""
    return f"({numero(x)})" if x < 0 else numero(x)
