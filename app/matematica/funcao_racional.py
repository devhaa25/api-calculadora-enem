"""Função racional do tipo (a·x + b) / (c·x + d)."""

from fractions import Fraction

from app.comum.formato import exato, numero, par, para_float
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.matematica.texto import fracao

n = numero


def resolver(a: Numero, b: Numero, c: Numero, d: Numero, x: Numero | None = None) -> Resposta:
    """f(x) = (a·x + b) / (c·x + d)."""
    fa, fb, fc, fd = map(fracao, (a, b, c, d))
    if fc == 0:
        raise ErroCalculo("O coeficiente c deve ser diferente de zero. Com c = 0, a função é do 1º grau.")
    if fa * fd == fb * fc:
        raise ErroCalculo("O numerador é múltiplo do denominador: a função é constante, fora do valor que zera o denominador.")
    proibido, horizontal = -fd / fc, fa / fc
    passos = [
        f"O denominador não pode ser zero: {par(c)}·x + {par(d)} ≠ 0, então x ≠ {exato(proibido)}",
        f"Assíntota vertical: x = {exato(proibido)}",
        f"Assíntota horizontal, valor de que f(x) se aproxima quando x cresce muito: y = a / c = {exato(horizontal)}",
    ]
    valores = {"proibido": para_float(proibido), "assintota_horizontal": para_float(horizontal), "zero": None}
    if fa:
        zero: Fraction = -fb / fa
        passos.append(f"Zero da função: {par(a)}·x + {par(b)} = 0, então x = {exato(zero)}")
        valores["zero"] = para_float(zero)
        texto = f"zero: x = {exato(zero)}"
    else:
        passos.append("O numerador é constante e diferente de zero: a função não tem zeros")
        texto = "não tem zeros"
    resultado = f"Domínio: x ≠ {exato(proibido)}; {texto}"
    dados = {"a": n(a), "b": n(b), "c": n(c), "d": n(d)}
    if x is not None:
        dados["x"] = n(x)
        fx = fracao(x)
        if fx == proibido:
            raise ErroCalculo(f"A função não existe para x = {n(x)}, porque o denominador fica igual a zero.")
        y = (fa * fx + fb) / (fc * fx + fd)
        passos.append(f"f({n(x)}) = ({par(a)}·{par(x)} + {par(b)}) / ({par(c)}·{par(x)} + {par(d)}) = {exato(y)}")
        resultado += f"; f({n(x)}) = {exato(y)}"
        valores["f_x"] = para_float(y)
    return Resposta(
        materia="matematica", titulo="Função racional", resultado=resultado, formula="f(x) = (a·x + b) / (c·x + d)",
        dados=dados, passos=passos,
        explicacao="Função racional é a divisão de dois polinômios. O gráfico se aproxima das assíntotas: nunca toca a vertical. É o caso do custo médio, em que um gasto fixo é dividido por mais unidades.",
        valores=valores,
    )
