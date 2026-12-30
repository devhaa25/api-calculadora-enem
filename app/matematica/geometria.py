"""Geometria plana, espacial e analítica."""

from fractions import Fraction
from math import hypot, pi, sqrt

from app.comum.formato import exato, numero, par
from app.comum.modelos import ErroCalculo, Resposta
from app.comum.validacao import exigir_positivos
from app.matematica.texto import em_pi

# Cada função devolve (nome, fórmula, conta com os valores, resultado, dimensão).
# A dimensão é 1 para comprimento, 2 para área e 3 para volume.
Medida = tuple[str, str, str, float, int]
n = numero


def _quadrado(lado):
    return [
        ("Área", "l²", f"{n(lado)}²", lado**2, 2),
        ("Perímetro", "4·l", f"4·{n(lado)}", 4 * lado, 1),
        ("Diagonal", "l·√2", f"{n(lado)}·√2", lado * sqrt(2), 1),
    ]


def _retangulo(base, altura):
    return [
        ("Área", "b·h", f"{n(base)}·{n(altura)}", base * altura, 2),
        ("Perímetro", "2·(b + h)", f"2·({n(base)} + {n(altura)})", 2 * (base + altura), 1),
        ("Diagonal", "√(b² + h²)", f"√({n(base)}² + {n(altura)}²)", hypot(base, altura), 1),
    ]


def _triangulo(base, altura):
    return [("Área", "b·h / 2", f"{n(base)}·{n(altura)} / 2", base * altura / 2, 2)]


def _trapezio(base, base_menor, altura):
    return [("Área", "(B + b)·h / 2", f"({n(base)} + {n(base_menor)})·{n(altura)} / 2", (base + base_menor) * altura / 2, 2)]


def _losango(diagonal_maior, diagonal_menor):
    d, e = diagonal_maior, diagonal_menor
    lado = hypot(d, e) / 2
    return [
        ("Área", "D·d / 2", f"{n(d)}·{n(e)} / 2", d * e / 2, 2),
        ("Lado", "√[(D / 2)² + (d / 2)²]", f"√({n(d / 2)}² + {n(e / 2)}²)", lado, 1),
        ("Perímetro", "4·lado", f"4·{n(lado)}", 4 * lado, 1),
    ]


def _hexagono(lado):
    return [
        ("Área", "3·l²·√3 / 2", f"3·{n(lado)}²·√3 / 2", 1.5 * sqrt(3) * lado**2, 2),
        ("Perímetro", "6·l", f"6·{n(lado)}", 6 * lado, 1),
    ]


def _circulo(raio):
    return [
        ("Área", "π·r²", f"π·{n(raio)}²", pi * raio**2, 2),
        ("Comprimento", "2·π·r", f"2·π·{n(raio)}", 2 * pi * raio, 1),
    ]


def _cubo(lado):
    return [
        ("Volume", "a³", f"{n(lado)}³", lado**3, 3),
        ("Área total", "6·a²", f"6·{n(lado)}²", 6 * lado**2, 2),
        ("Diagonal", "a·√3", f"{n(lado)}·√3", lado * sqrt(3), 1),
    ]


def _paralelepipedo(comprimento, largura, altura):
    a, b, c = comprimento, largura, altura
    return [
        ("Volume", "a·b·c", f"{n(a)}·{n(b)}·{n(c)}", a * b * c, 3),
        ("Área total", "2·(a·b + a·c + b·c)", f"2·({n(a * b)} + {n(a * c)} + {n(b * c)})", 2 * (a * b + a * c + b * c), 2),
        ("Diagonal", "√(a² + b² + c²)", f"√({n(a)}² + {n(b)}² + {n(c)}²)", hypot(a, b, c), 1),
    ]


def _cilindro(raio, altura):
    return [
        ("Volume", "π·r²·h", f"π·{n(raio)}²·{n(altura)}", pi * raio**2 * altura, 3),
        ("Área total", "2·π·r·(r + h)", f"2·π·{n(raio)}·({n(raio)} + {n(altura)})", 2 * pi * raio * (raio + altura), 2),
    ]


def _cone(raio, altura):
    g = hypot(raio, altura)
    return [
        ("Volume", "π·r²·h / 3", f"π·{n(raio)}²·{n(altura)} / 3", pi * raio**2 * altura / 3, 3),
        ("Geratriz (g)", "√(r² + h²)", f"√({n(raio)}² + {n(altura)}²)", g, 1),
        ("Área total", "π·r·(r + g)", f"π·{n(raio)}·({n(raio)} + {n(g)})", pi * raio * (raio + g), 2),
    ]


def _piramide(lado, altura):
    apotema = hypot(lado / 2, altura)
    return [
        ("Volume", "l²·h / 3", f"{n(lado)}²·{n(altura)} / 3", lado**2 * altura / 3, 3),
        ("Apótema (ap)", "√[(l / 2)² + h²]", f"√({n(lado / 2)}² + {n(altura)}²)", apotema, 1),
        ("Área total", "l² + 2·l·ap", f"{n(lado)}² + 2·{n(lado)}·{n(apotema)}", lado**2 + 2 * lado * apotema, 2),
    ]


def _prisma(lados: int, lado, altura):
    # O hexágono regular é formado por 6 triângulos equiláteros, de área l²·√3 / 4 cada.
    triangulos = 1 if lados == 3 else 6
    base = triangulos * lado**2 * sqrt(3) / 4
    formula, conta = ("l²·√3 / 4", f"{n(lado)}²·√3 / 4") if lados == 3 else ("3·l²·√3 / 2", f"3·{n(lado)}²·√3 / 2")
    return [
        ("Área da base (Ab)", formula, conta, base, 2),
        ("Volume", "Ab·h", f"{n(base)}·{n(altura)}", base * altura, 3),
        ("Área total", f"2·Ab + {lados}·l·h", f"2·{n(base)} + {lados}·{n(lado)}·{n(altura)}", 2 * base + lados * lado * altura, 2),
    ]


def _tronco_de_cone(raio, raio_menor, altura):
    g = hypot(raio - raio_menor, altura)
    volume = pi * altura * (raio**2 + raio * raio_menor + raio_menor**2) / 3
    total = pi * (raio**2 + raio_menor**2 + (raio + raio_menor) * g)
    maior, menor = n(raio), n(raio_menor)
    return [
        ("Volume", "π·h·(R² + R·r + r²) / 3", f"π·{n(altura)}·({maior}² + {maior}·{menor} + {menor}²) / 3", volume, 3),
        ("Geratriz (g)", "√[(R - r)² + h²]", f"√[({maior} - {menor})² + {n(altura)}²]", g, 1),
        ("Área total", "π·[R² + r² + (R + r)·g]", f"π·[{maior}² + {menor}² + ({maior} + {menor})·{n(g)}]", total, 2),
    ]


def _esfera(raio):
    return [
        ("Volume", "4·π·r³ / 3", f"4·π·{n(raio)}³ / 3", 4 * pi * raio**3 / 3, 3),
        ("Área da superfície", "4·π·r²", f"4·π·{n(raio)}²", 4 * pi * raio**2, 2),
    ]


# figura: (nome, função, medidas necessárias, explicação)
PLANAS = {
    "quadrado": ("Quadrado", _quadrado, ["lado"], "Todos os lados são iguais e todos os ângulos são retos."),
    "retangulo": ("Retângulo", _retangulo, ["base", "altura"], "A diagonal divide o retângulo em dois triângulos retângulos, por isso vale o teorema de Pitágoras."),
    "triangulo": ("Triângulo", _triangulo, ["base", "altura"], "A área é metade da de um paralelogramo de mesma base e altura."),
    "trapezio": ("Trapézio", _trapezio, ["base", "base_menor", "altura"], "A área equivale à média das bases multiplicada pela altura."),
    "losango": ("Losango", _losango, ["diagonal_maior", "diagonal_menor"], "As diagonais se cruzam no meio e formam ângulos retos, criando quatro triângulos retângulos."),
    "hexagono": ("Hexágono regular", _hexagono, ["lado"], "O hexágono regular é formado por seis triângulos equiláteros."),
    "circulo": ("Círculo", _circulo, ["raio"], "π é a razão entre o comprimento da circunferência e o seu diâmetro. Se o exercício usar π = 3 ou 3,14, o resultado muda um pouco."),
}
ESPACIAIS = {
    "cubo": ("Cubo", _cubo, ["lado"], "O cubo tem seis faces quadradas iguais."),
    "paralelepipedo": ("Paralelepípedo", _paralelepipedo, ["comprimento", "largura", "altura"], "As faces opostas são iguais, por isso a soma das três áreas é multiplicada por 2."),
    "cilindro": ("Cilindro reto", _cilindro, ["raio", "altura"], "O volume é a área da base multiplicada pela altura."),
    "cone": ("Cone reto", _cone, ["raio", "altura"], "O volume do cone é um terço do volume do cilindro de mesma base e altura."),
    "piramide": ("Pirâmide de base quadrada", _piramide, ["lado", "altura"], "O volume da pirâmide é um terço do volume do prisma de mesma base e altura."),
    "prisma_triangular": ("Prisma triangular regular", lambda lado, altura: _prisma(3, lado, altura), ["lado", "altura"], "O volume de todo prisma é a área da base multiplicada pela altura. A base é um triângulo equilátero, e as três faces laterais são retângulos."),
    "prisma_hexagonal": ("Prisma hexagonal regular", lambda lado, altura: _prisma(6, lado, altura), ["lado", "altura"], "O volume de todo prisma é a área da base multiplicada pela altura. A base é formada por seis triângulos equiláteros."),
    "tronco_de_cone": ("Tronco de cone", _tronco_de_cone, ["raio", "raio_menor", "altura"], "O tronco é o que sobra de um cone cortado por um plano paralelo à base, como um copo ou um balde."),
    "esfera": ("Esfera", _esfera, ["raio"], "Todos os pontos da superfície estão à mesma distância do centro."),
}


def resolver_figura(figuras: dict, figura: str, **medidas: float | None) -> Resposta:
    nome, calcular, precisa, explicacao = figuras[figura]
    if any(medidas.get(m) is None for m in precisa):
        raise ErroCalculo(f"Para {nome.lower()}, informe: {', '.join(m.replace('_', ' ') for m in precisa)}.")
    usadas = {m: medidas[m] for m in precisa}
    exigir_positivos(**usadas)
    if figura == "trapezio" and usadas["base_menor"] > usadas["base"]:
        raise ErroCalculo("A base menor não pode ser maior que a base maior.")
    if figura == "losango" and usadas["diagonal_menor"] > usadas["diagonal_maior"]:
        raise ErroCalculo("A diagonal menor não pode ser maior que a diagonal maior.")
    if figura == "tronco_de_cone" and usadas["raio_menor"] >= usadas["raio"]:
        raise ErroCalculo("O raio menor deve ser menor que o raio da base.")
    resultados: list[Medida] = calcular(**usadas)

    def com_unidade(valor: float, dimensao: int, com_pi: bool = False) -> str:
        return f"{em_pi(valor) if com_pi else n(valor)} {['u', 'u²', 'u³'][dimensao - 1]}"

    def escrever(em_decimal: bool) -> str:
        return "; ".join(f"{r[0]} = {com_unidade(r[3], r[4], not em_decimal and 'π' in r[1])}" for r in resultados)

    def passo(nome: str, formula: str, conta: str, valor: float, dimensao: int) -> str:
        decimal = com_unidade(valor, dimensao)
        final = f"{com_unidade(valor, dimensao, True)} ≈ {decimal}" if "π" in formula else decimal
        return f"{nome} = {formula} = {conta} = {final}"

    return Resposta(
        materia="matematica",
        titulo=nome,
        resultado=escrever(em_decimal=False),
        resultado_decimal=escrever(em_decimal=True) if any("π" in r[1] for r in resultados) else None,
        formula="; ".join(f"{r[0]} = {r[1]}" for r in resultados),
        dados={m.replace("_", " "): n(v) for m, v in usadas.items()},
        passos=[passo(*r) for r in resultados],
        explicacao=f"{explicacao} A letra u representa a unidade usada nas medidas, como cm ou m.",
        valores={r[0]: r[3] for r in resultados},
    )


def resolver_dois_pontos(xa: float, ya: float, xb: float, yb: float) -> Resposta:
    ax, ay, bx, by = (Fraction(str(v)) for v in (xa, ya, xb, yb))
    dx, dy = bx - ax, by - ay
    if dx == dy == 0:
        raise ErroCalculo("Os dois pontos são iguais. Informe pontos diferentes.")
    distancia = hypot(float(dx), float(dy))
    mx, my = (ax + bx) / 2, (ay + by) / 2
    passos = [
        f"Distância: d = √[({n(xb)} - {par(xa)})² + ({n(yb)} - {par(ya)})²] = √({par(dx)}² + {par(dy)}²) = {n(distancia)}",
        f"Ponto médio: M = (({n(xa)} + {par(xb)}) / 2; ({n(ya)} + {par(yb)}) / 2) = ({n(mx)}; {n(my)})",
    ]
    valores: dict = {"distancia": distancia, "ponto_medio": [float(mx), float(my)]}
    if dx == 0:
        reta = f"x = {n(xa)}"
        passos.append("Os pontos têm o mesmo x: a reta é vertical e não tem coeficiente angular.")
        valores |= {"angular": None, "linear": None}
    else:
        m = dy / dx
        k = ay - m * ax
        inclinado = "" if m == 1 else "-" if m == -1 else f"({exato(m)})" if "/" in exato(m) else exato(m)
        parte_x = f"{inclinado}x" if m else ""
        parte_k = "" if k == 0 and m else (f" {'-' if k < 0 else '+'} {exato(abs(k))}" if m else exato(k))
        reta = f"y = {parte_x}{parte_k}"
        passos += [
            f"Coeficiente angular: m = (yb - ya) / (xb - xa) = {n(dy)} / {par(dx)} = {exato(m)}",
            f"Coeficiente linear: k = ya - m·xa = {n(ya)} - {f'({exato(m)})' if m < 0 else exato(m)}·{par(xa)} = {exato(k)}",
        ]
        valores |= {"angular": float(m), "linear": float(k)}
    passos.append(f"Equação da reta: {reta}")
    return Resposta(
        materia="matematica",
        titulo="Distância, ponto médio e reta",
        resultado=f"Distância: d = {n(distancia)}; ponto médio: M = ({n(mx)}; {n(my)}); reta: {reta}",
        formula="d = √[(xb - xa)² + (yb - ya)²]; M = ((xa + xb) / 2; (ya + yb) / 2); m = (yb - ya) / (xb - xa); y = m·x + k",
        dados={"A": f"({n(xa)}; {n(ya)})", "B": f"({n(xb)}; {n(yb)})"},
        passos=passos,
        explicacao="A distância vem do teorema de Pitágoras. O coeficiente angular mostra quanto y varia quando x aumenta 1 unidade.",
        valores=valores,
    )
