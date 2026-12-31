"""Notação científica, ordem de grandeza e vetores."""

from decimal import Decimal
from math import atan2, cos, degrees, hypot, radians, sin, sqrt

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Numero, NumeroGrande, Resposta
from app.comum.validacao import exigir_positivos

n = numero


def resolver_notacao(valor: NumeroGrande) -> Resposta:
    if valor == 0:
        raise ErroCalculo("O zero não tem notação científica. Informe outro valor.")
    # Decimal guarda os algarismos digitados, sem os erros de arredondamento do float.
    digitado = Decimal(str(valor))
    expoente = digitado.adjusted()
    significativos = digitado.scaleb(-expoente).normalize()
    mantissa = float(significativos)
    # Aqui a mantissa é a própria resposta: ela sai com todos os algarismos, sem numero().
    texto = f"{significativos:f}".replace(".", ",")
    escrito = f"{digitado.normalize():f}".replace(".", ",")
    ordem = expoente + (abs(mantissa) >= sqrt(10))
    if expoente == 0:
        movimento = "O número já tem um só algarismo, diferente de zero, antes da vírgula: o expoente é 0"
    else:
        lado, sinal = ("esquerda", "positivo") if expoente > 0 else ("direita", "negativo")
        casas = abs(expoente)
        movimento = f"A vírgula anda {casas} casa{'s' if casas > 1 else ''} para a {lado}: o expoente é {sinal}, {expoente}"
    comparacao = "maior ou igual a" if ordem > expoente else "menor que"
    return Resposta(
        materia="fisica", titulo="Notação científica e ordem de grandeza",
        resultado=f"{texto}·10^{expoente}; Ordem de grandeza: 10^{ordem}",
        formula="N = a·10^n, com 1 ≤ |a| < 10", dados={"N": escrito},
        passos=[
            movimento,
            f"{escrito} = {texto}·10^{expoente}",
            f"Ordem de grandeza: {texto.lstrip('-')} é {comparacao} √10 ≈ 3,1623, então "
            + (f"soma 1 ao expoente: 10^{ordem}" if ordem > expoente else f"mantém o expoente: 10^{ordem}"),
        ],
        explicacao="A notação científica facilita escrever e comparar números muito grandes ou muito pequenos. A ordem de grandeza é a potência de 10 mais próxima. Alguns livros usam 5,5 no lugar de √10 como limite.",
        valores={"mantissa": mantissa, "expoente": expoente, "ordem": ordem},
    )


def _limpar(x: float, escala: float) -> float:
    """cos 90° dá 6·10^-17 no computador; aqui vira zero."""
    return 0.0 if abs(x) < 1e-12 * escala else x


def resolver_soma_de_vetores(a: Numero, b: Numero, angulo: Numero) -> Resposta:
    exigir_positivos(**{"vetor a": a, "vetor b": b})
    if not 0 <= angulo <= 180:
        raise ErroCalculo("O ângulo entre os vetores deve estar entre 0° e 180°.")
    t = radians(angulo)
    x, y = a + b * _limpar(cos(t), 1), b * _limpar(sin(t), 1)
    s, d = _limpar(hypot(x, y), a + b), hypot(a - b * _limpar(cos(t), 1), y)
    casos = {0: "Mesmo sentido: basta somar os módulos", 90: "Vetores perpendiculares: o cosseno é zero e sobra o teorema de Pitágoras", 180: "Sentidos opostos: basta subtrair os módulos"}
    passos = [casos[angulo]] if angulo in casos else []
    passos.append(f"S = √(a² + b² + 2·a·b·cos θ) = √({n(a)}² + {n(b)}² + 2·{n(a)}·{n(b)}·cos {n(angulo)}°) = {n(s)}")
    valores = {"soma": s, "diferenca": d, "direcao": None}
    if s:
        direcao = degrees(atan2(y, x))
        valores["direcao"] = direcao
        passos.append(f"Ângulo entre S e a: tg α = b·sen θ / (a + b·cos θ), então α = {n(direcao)}°")
    else:
        passos.append("Os vetores se anulam: a resultante é zero")
    passos.append(f"Diferença: |a - b| = √(a² + b² - 2·a·b·cos θ) = {n(d)}")
    return Resposta(
        materia="fisica", titulo="Soma de vetores", resultado=f"Soma: S = {n(s)}; Diferença: D = {n(d)}",
        formula="S = √(a² + b² + 2·a·b·cos θ); D = √(a² + b² - 2·a·b·cos θ)", dados={"a": n(a), "b": n(b), "θ": f"{n(angulo)}°"}, passos=passos,
        explicacao="Grandezas vetoriais, como força e velocidade, têm módulo, direção e sentido: não basta somar os números. As escalares, como massa e tempo, somam-se normalmente. θ é o ângulo entre os vetores com a mesma origem.",
        valores=valores,
    )


def resolver_decomposicao(modulo: Numero, angulo: Numero) -> Resposta:
    exigir_positivos(**{"módulo": modulo})
    if not 0 <= angulo <= 360:
        raise ErroCalculo("O ângulo deve estar entre 0° e 360°.")
    x, y = (modulo * _limpar(f(radians(angulo)), 1) + 0.0 for f in (cos, sin))
    return Resposta(
        materia="fisica", titulo="Decomposição de um vetor", resultado=f"Vx = {n(x)}; Vy = {n(y)}",
        formula="Vx = V·cos θ; Vy = V·sen θ", dados={"V": n(modulo), "θ": f"{n(angulo)}°"},
        passos=[
            f"Vx = {n(modulo)}·cos {n(angulo)}° = {n(x)}",
            f"Vy = {n(modulo)}·sen {n(angulo)}° = {n(y)}",
            f"Conferindo por Pitágoras: V = √(Vx² + Vy²) = √({par(x)}² + {par(y)}²) = {n(modulo)}",
        ],
        explicacao="As componentes são as sombras do vetor nos eixos x e y. Se elas agem juntas, têm o mesmo efeito do vetor. O ângulo é medido a partir do eixo x; componente negativa aponta para o sentido contrário ao do eixo.",
        valores={"x": x, "y": y},
    )
