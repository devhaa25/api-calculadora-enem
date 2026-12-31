"""Equação do 1º grau, a·x + b = 0, e a reta que ela representa."""

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Resposta


def resolver(a: float, b: float) -> Resposta:
    if a == 0:
        raise ErroCalculo("O coeficiente 'a' não pode ser zero: não haveria incógnita.")

    raiz = -b / a + 0.0  # + 0.0 transforma -0.0 em 0.0
    menos_b = -b + 0.0
    return Resposta(
        materia="matematica",
        titulo="Equação do 1º grau",
        resultado=f"x = {numero(raiz)}",
        formula="a·x + b = 0; x = -b / a",
        dados={"a": numero(a), "b": numero(b)},
        passos=[
            f"Equação: {par(a)}·x + {par(b)} = 0",
            f"Passando b para o outro lado, o sinal troca: {par(a)}·x = {numero(menos_b)}",
            f"Dividindo por a: x = {numero(menos_b)} / {par(a)} = {numero(raiz)}",
            f"Conferindo: {par(a)}·{par(raiz)} + {par(b)} = {numero(a * raiz + b)}",
        ],
        explicacao=(
            f"No gráfico, y = a·x + b é uma reta {'crescente, porque a > 0' if a > 0 else 'decrescente, porque a < 0'}. "
            "A solução da equação é o ponto em que ela corta o eixo x."
        ),
        valores={"raiz": raiz, "corte_y": b, "crescente": a > 0},
    )
