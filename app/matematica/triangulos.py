"""Trigonometria no triângulo retângulo e em triângulos quaisquer. Ângulos em graus."""

from math import acos, asin, atan2, cos, degrees, hypot, radians, sin, sqrt, tan

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Resposta


def _validar_lados(*lados: float | None) -> None:
    if any(lado is not None and lado < 1e-6 for lado in lados):
        raise ErroCalculo("Os lados devem ser maiores que zero (mínimo de 0,000001).")


def _validar_angulos(maximo: int, *angulos: float | None) -> None:
    if any(ang is not None and not 0.01 <= ang <= maximo - 0.01 for ang in angulos):
        raise ErroCalculo(f"O ângulo deve estar em graus, entre 0,01° e {maximo - 1},99°.")


def resolver_retangulo(
    oposto: float | None = None,
    adjacente: float | None = None,
    hipotenusa: float | None = None,
    angulo: float | None = None,
) -> Resposta:
    informados = {"oposto": oposto, "adjacente": adjacente, "hipotenusa": hipotenusa, "angulo": angulo}
    dados = {k: v for k, v in informados.items() if v is not None}
    if len(dados) != 2:
        raise ErroCalculo("Informe exatamente 2 dos 4 dados: oposto, adjacente, hipotenusa e angulo.")
    _validar_lados(oposto, adjacente, hipotenusa)
    _validar_angulos(90, angulo)
    if hipotenusa is not None and max(oposto or 0, adjacente or 0) >= hipotenusa:
        raise ErroCalculo("A hipotenusa deve ser maior que os catetos.")

    o, a, h, ang = oposto, adjacente, hipotenusa, angulo
    if ang is None:
        if h is None:
            h = hypot(o, a)
            ang = degrees(atan2(o, a))
            passos = [
                "Pitágoras: h² = oposto² + adjacente²",
                f"h = √({numero(o)}² + {numero(a)}²) = {numero(h)}",
                f"tg θ = oposto / adjacente = {numero(o)} / {numero(a)} = {numero(o / a)}",
            ]
        else:
            cateto = o if a is None else a
            outro = sqrt((h - cateto) * (h + cateto))
            nome = "adjacente" if a is None else "oposto"
            passos = [
                f"Pitágoras: {nome}² = h² - cateto²",
                f"{nome} = √({numero(h)}² - {numero(cateto)}²) = {numero(outro)}",
            ]
            if a is None:
                a, ang = outro, degrees(asin(o / h))
                passos.append(f"sen θ = oposto / h = {numero(o)} / {numero(h)} = {numero(o / h)}")
            else:
                o, ang = outro, degrees(acos(a / h))
                passos.append(f"cos θ = adjacente / h = {numero(a)} / {numero(h)} = {numero(a / h)}")
        passos.append(f"θ = {numero(ang)}°")
    else:
        rad, g = radians(ang), f"{numero(ang)}°"
        s, c, t = sin(rad), cos(rad), tan(rad)
        if h is not None:
            o, a = h * s, h * c
            passos = [
                f"sen θ = oposto / h, então oposto = h·sen {g} = {numero(h)}·{numero(s)} = {numero(o)}",
                f"cos θ = adjacente / h, então adjacente = h·cos {g} = {numero(h)}·{numero(c)} = {numero(a)}",
            ]
        elif o is not None:
            a, h = o / t, o / s
            passos = [
                f"tg θ = oposto / adjacente, então adjacente = oposto / tg {g} = {numero(o)} / {numero(t)} = {numero(a)}",
                f"sen θ = oposto / h, então h = oposto / sen {g} = {numero(o)} / {numero(s)} = {numero(h)}",
            ]
        else:
            o, h = a * t, a / c
            passos = [
                f"tg θ = oposto / adjacente, então oposto = adjacente·tg {g} = {numero(a)}·{numero(t)} = {numero(o)}",
                f"cos θ = adjacente / h, então h = adjacente / cos {g} = {numero(a)} / {numero(c)} = {numero(h)}",
            ]
    passos.append(f"O outro ângulo agudo é 90° - {numero(ang)}° = {numero(90 - ang)}°")

    valores = {"oposto": o, "adjacente": a, "hipotenusa": h, "angulo": ang}
    nomes = {"oposto": "cateto oposto", "adjacente": "cateto adjacente", "hipotenusa": "hipotenusa", "angulo": "θ"}

    def texto(k: str) -> str:
        return numero(valores[k]) + ("°" if k == "angulo" else "")

    return Resposta(
        materia="matematica",
        titulo="Triângulo retângulo",
        resultado=" e ".join(f"{nomes[k]} = {texto(k)}" for k in valores if k not in dados),
        formula="sen θ = oposto / h; cos θ = adjacente / h; tg θ = oposto / adjacente; h² = oposto² + adjacente²",
        dados={nomes[k]: texto(k) for k in dados},
        passos=passos,
        explicacao="Oposto e adjacente são definidos em relação ao ângulo θ. A hipotenusa fica em frente ao ângulo reto.",
        valores=valores,
    )


def _angulo_por_cossenos(oposto: float, x: float, y: float) -> tuple[float, float]:
    cosseno = max(-1.0, min(1.0, (x**2 + y**2 - oposto**2) / (2 * x * y)))
    return cosseno, degrees(acos(cosseno))


def _responder_triangulo(titulo: str, formula: str, dados: dict[str, str], passos: list[str],
                         lados: tuple[float, float, float], angulos: tuple[float, float, float]) -> Resposta:
    area = lados[0] * lados[1] * sin(radians(angulos[2])) / 2
    passos.append(
        f"Área = a·b·sen C / 2 = {numero(lados[0])}·{numero(lados[1])}·sen {numero(angulos[2])}° / 2 = {numero(area)}"
    )
    maior = max(angulos)
    tipo = "retângulo" if abs(maior - 90) < 1e-6 else "obtusângulo" if maior > 90 else "acutângulo"
    todos = {
        **{n: numero(v) for n, v in zip("abc", lados)},
        **{n: f"{numero(v)}°" for n, v in zip("ABC", angulos)},
    }
    return Resposta(
        materia="matematica",
        titulo=titulo,
        resultado=", ".join(f"{k} = {v}" for k, v in todos.items() if k not in dados),
        formula=formula,
        dados=dados,
        passos=passos,
        explicacao=f"Cada ângulo (A, B, C) fica em frente ao lado de mesma letra. O maior ângulo mede {numero(maior)}°, então o triângulo é {tipo}.",
        valores={"lados": lados, "angulos": angulos, "area": area, "tipo": tipo},
    )


def resolver_cossenos(a: float, b: float, c: float | None = None, angulo_c: float | None = None) -> Resposta:
    """Recebe os três lados, ou os lados a e b com o ângulo C entre eles."""
    if (c is None) == (angulo_c is None):
        raise ErroCalculo("Informe a e b com o lado c ou com o ângulo C entre eles, mas não os dois.")
    _validar_lados(a, b, c)
    _validar_angulos(180, angulo_c)
    dados = {"a": numero(a), "b": numero(b)}
    if c is None:
        dados["C"] = f"{numero(angulo_c)}°"
        # Forma equivalente à lei dos cossenos, mais precisa para ângulos pequenos.
        c = sqrt((a - b) ** 2 + 4 * a * b * sin(radians(angulo_c) / 2) ** 2)
        passos = [
            "Lei dos cossenos: c² = a² + b² - 2·a·b·cos C",
            f"c² = {numero(a)}² + {numero(b)}² - 2·{numero(a)}·{numero(b)}·cos {numero(angulo_c)}° = {numero(c**2)}",
            f"c = {numero(c)}",
        ]
    else:
        dados["c"] = numero(c)
        menor, medio, maior = sorted((a, b, c))
        if menor + medio <= maior:
            raise ErroCalculo("Esses lados não formam um triângulo: cada lado deve ser menor que a soma dos outros dois.")
        cosseno, angulo_c = _angulo_por_cossenos(c, a, b)
        passos = [
            "Lei dos cossenos: cos C = (a² + b² - c²) / (2·a·b)",
            f"cos C = ({numero(a)}² + {numero(b)}² - {numero(c)}²) / (2·{numero(a)}·{numero(b)}) = {numero(cosseno)}",
            f"C = {numero(angulo_c)}°",
        ]
    cosseno, angulo_a = _angulo_por_cossenos(a, b, c)
    angulo_b = 180 - angulo_a - angulo_c
    passos += [
        f"cos A = (b² + c² - a²) / (2·b·c) = {numero(cosseno)}, então A = {numero(angulo_a)}°",
        f"B = 180° - A - C = {numero(angulo_b)}°",
    ]
    return _responder_triangulo(
        "Lei dos cossenos", "c² = a² + b² - 2·a·b·cos C", dados, passos, (a, b, c), (angulo_a, angulo_b, angulo_c)
    )


def resolver_senos(a: float, angulo_a: float, angulo_b: float) -> Resposta:
    """Recebe um lado, o ângulo oposto a ele e mais um ângulo."""
    _validar_lados(a)
    _validar_angulos(180, angulo_a, angulo_b)
    if angulo_a + angulo_b >= 180:
        raise ErroCalculo("A soma de dois ângulos de um triângulo deve ser menor que 180°.")
    angulo_c = 180 - angulo_a - angulo_b
    sa, sb, sc = (sin(radians(x)) for x in (angulo_a, angulo_b, angulo_c))
    b, c = a * sb / sa, a * sc / sa
    passos = [
        f"C = 180° - {numero(angulo_a)}° - {numero(angulo_b)}° = {numero(angulo_c)}°",
        "Lei dos senos: a / sen A = b / sen B = c / sen C",
        f"b = a·sen B / sen A = {numero(a)}·{numero(sb)} / {numero(sa)} = {numero(b)}",
        f"c = a·sen C / sen A = {numero(a)}·{numero(sc)} / {numero(sa)} = {numero(c)}",
    ]
    dados = {"a": numero(a), "A": f"{numero(angulo_a)}°", "B": f"{numero(angulo_b)}°"}
    return _responder_triangulo(
        "Lei dos senos", "a / sen A = b / sen B = c / sen C", dados, passos, (a, b, c), (angulo_a, angulo_b, angulo_c)
    )
