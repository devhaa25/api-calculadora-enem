"""Função do 1º grau: raiz, crescimento e valor em um ponto."""

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Resposta


def resolver(a: float, b: float, x: float | None = None) -> Resposta:
    if a == 0:
        raise ErroCalculo("O coeficiente 'a' não pode ser zero: a função seria constante.")

    raiz = -b / a + 0.0  # + 0.0 transforma -0.0 em 0.0
    passos = [
        "Raiz: a·x + b = 0, então x = -b / a",
        f"x = {numero(-b)} / {par(a)} = {numero(raiz)}",
        f"Corte no eixo y: f(0) = b = {numero(b)}",
    ]
    dados = {"a": numero(a), "b": numero(b)}
    resultado = f"Raiz: x = {numero(raiz)}"
    valores = {"raiz": raiz, "corte_y": b, "crescente": a > 0}
    if x is not None:
        y = a * x + b
        dados["x"] = numero(x)
        passos.append(f"f({numero(x)}) = {par(a)}·{par(x)} + {par(b)} = {numero(y)}")
        resultado += f"; f({numero(x)}) = {numero(y)}"
        valores["y"] = y

    sinal, tipo = (">", "crescente") if a > 0 else ("<", "decrescente")
    return Resposta(
        materia="matematica",
        titulo="Função do 1º grau",
        resultado=resultado,
        formula="f(x) = a·x + b",
        dados=dados,
        passos=passos,
        explicacao=(
            f"O gráfico é uma reta. Como a {sinal} 0, a função é {tipo}. "
            "A raiz é o ponto em que a reta corta o eixo x."
        ),
        valores=valores,
    )
