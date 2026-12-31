"""Trigonometria no triângulo retângulo e em triângulos quaisquer. Ângulos em graus."""

from math import acos, asin, atan, atan2, cos, degrees, hypot, isfinite, radians, sin, sqrt, tan
from typing import Literal

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Resposta
from app.matematica.texto import fracao


def _validar_lados(*lados: float | None) -> None:
    if any(lado is not None and lado < 1e-6 for lado in lados):
        raise ErroCalculo("Os lados devem ser maiores que zero (mínimo de 0,000001).")


def _validar_angulos(maximo: int, *angulos: float | None) -> None:
    if any(ang is not None and not 0.01 <= ang <= maximo - 0.01 for ang in angulos):
        raise ErroCalculo(f"O ângulo deve estar em graus, entre 0,01° e {maximo - 1},99°.")


def resolver_retangulo(
    a: float | None = None, b: float | None = None, h: float | None = None, angulo: float | None = None,
    altura: float | None = None, m: float | None = None, n: float | None = None,
    modo: Literal["hipotenusa", "seno", "cosseno", "tangente", "metricas"] | None = None,
) -> Resposta:
    """h é a hipotenusa; a é o cateto oposto a θ e b, o adjacente. m e n são as projeções de a e de b sobre a hipotenusa.

    Com `modo`, usa só uma fórmula. Sem ele, aceita 2 dos 7 valores e acha todos os outros."""
    if modo in RAZOES:
        return _resolver_razao(modo, {"a": a, "b": b, "h": h, "θ": angulo})
    if modo == "hipotenusa":
        return _resolver_pitagoras(a, b, h)
    if modo == "metricas":
        angulo = None
    medidas = {"h": h, "a": a, "b": b, "altura": altura, "m": m, "n": n}
    v = {k: x for k, x in medidas.items() if x is not None}
    if len(v) + (angulo is not None) != 2 or not v:
        raise ErroCalculo("Preencha exatamente 2 dos 6 valores." if modo else "Preencha exatamente 2 dos 7 valores. Se um deles for o ângulo θ, o outro deve ser uma medida.")
    _validar_lados(*v.values())
    _validar_angulos(90, angulo)
    dados = {k: numero(x) for k, x in v.items()}
    passos: list[str] = []

    def guardar(nome: str, valor: float, conta: str) -> None:
        if not (isfinite(valor) and valor > 1e-12):
            raise ErroCalculo("Não existe triângulo retângulo com essas medidas. A hipotenusa é o maior lado, e a altura é menor que os catetos.")
        v[nome] = valor
        passos.append(f"{conta} = {numero(valor)}")

    if angulo is not None:
        dados["θ"] = f"{numero(angulo)}°"
        _medidas_pelo_angulo(v, angulo, guardar)
    else:
        _hipotenusa_e_projecao(v, guardar)
        h = v["h"]
        if "n" not in v:
            guardar("n", h - v["m"], f"n = h - m = {numero(h)} - {numero(v['m'])}")
        if "a" not in v:
            guardar("a", sqrt(h * v["m"]), f"De a² = h·m: a = √({numero(h)}·{numero(v['m'])})")
        if "b" not in v:
            guardar("b", sqrt(h * v["n"]), f"De b² = h·n: b = √({numero(h)}·{numero(v['n'])})")
        angulo = degrees(atan2(v["a"], v["b"]))
        if not modo:
            passos.append(f"tg θ = a / b = {numero(v['a'])} / {numero(v['b'])} = {numero(v['a'] / v['b'])}")
            passos.append(f"θ = {numero(angulo)}°")
    if "altura" not in v:
        guardar("altura", v["a"] * v["b"] / v["h"], f"De h·altura = a·b: altura = {numero(v['a'])}·{numero(v['b'])} / {numero(v['h'])}")
    if not modo:
        passos.append(f"O outro ângulo agudo é 90° - {numero(angulo)}° = {numero(90 - angulo)}°")
    textos = {"h": numero(v["h"]), "a": numero(v["a"]), "b": numero(v["b"]), "θ": f"{numero(angulo)}°",
              **{k: numero(v[k]) for k in ("altura", "m", "n")}}
    if modo:
        textos.pop("θ")
    return Resposta(
        materia="matematica",
        titulo="Triângulo retângulo",
        resultado="; ".join(f"{k} = {x}" for k, x in textos.items() if k not in dados),
        formula="a² = h·m; b² = h·n; altura² = m·n; h·altura = a·b; h = m + n" if modo else "h² = a² + b²; sen θ = a / h; cos θ = b / h; tg θ = a / b; a² = h·m; b² = h·n; altura² = m·n; h·altura = a·b",
        dados=dados,
        passos=passos,
        explicacao=(
            ("m é a projeção do cateto a sobre a hipotenusa, e n, a do cateto b. " if modo else "O cateto a fica em frente ao ângulo θ, e o b, ao lado dele. ")
            + "A altura divide o triângulo em dois menores, semelhantes ao original: é daí que vêm as relações com m e n."
        ),
        valores={**{k: v[k] for k in medidas}, "angulo": angulo},
    )


# modo: (nome, em cima, embaixo, função, inversa, seno ou cosseno dos ângulos conhecidos)
RAZOES = {
    "seno": ("sen", "a", "h", sin, asin, {30: "1/2", 45: "√2 / 2", 60: "√3 / 2"}),
    "cosseno": ("cos", "b", "h", cos, acos, {30: "√3 / 2", 45: "√2 / 2", 60: "1/2"}),
    "tangente": ("tg", "a", "b", tan, atan, {30: "√3 / 3", 45: "1", 60: "√3"}),
}


def _todas_as_medidas(a: float, b: float, h: float) -> dict[str, float]:
    """Para o desenho, que usa a forma do triângulo inteiro."""
    return {"h": h, "a": a, "b": b, "altura": a * b / h, "m": a * a / h, "n": b * b / h, "angulo": degrees(atan2(a, b))}


def _resolver_pitagoras(a: float | None, b: float | None, h: float | None) -> Resposta:
    dados = {k: x for k, x in {"a": a, "b": b, "h": h}.items() if x is not None}
    if len(dados) != 2:
        raise ErroCalculo("Preencha exatamente 2 dos 3 valores: h, a e b.")
    _validar_lados(*dados.values())
    passos = ["Teorema de Pitágoras: h² = a² + b²"]
    if h is None:
        achado, x = "h", hypot(a, b)
        h = x
        passos += [f"h² = {numero(a)}² + {numero(b)}² = {numero(a * a + b * b)}", f"h = √{numero(a * a + b * b)} = {numero(x)}"]
    else:
        achado, outro = ("b", "a") if b is None else ("a", "b")
        cateto = dados[outro]
        if cateto >= h:
            raise ErroCalculo("A hipotenusa deve ser maior que os catetos.")
        x = sqrt((h - cateto) * (h + cateto))
        a, b = (x, b) if achado == "a" else (a, x)
        passos += [f"{achado}² = h² - {outro}² = {numero(h)}² - {numero(cateto)}² = {numero(h * h - cateto * cateto)}",
                   f"{achado} = √{numero(h * h - cateto * cateto)} = {numero(x)}"]
    return Resposta(
        materia="matematica", titulo="Triângulo retângulo: hipotenusa", resultado=f"{achado} = {numero(x)}",
        formula="h² = a² + b²", dados={k: numero(v) for k, v in dados.items()}, passos=passos,
        explicacao="Só vale no triângulo retângulo. Use quando o problema tem os lados, mas nenhum ângulo além do reto.",
        valores=_todas_as_medidas(a, b, h),
    )


def _resolver_razao(modo: str, medidas: dict[str, float | None]) -> Resposta:
    """Seno, cosseno ou tangente: com 2 dos 3 valores da fórmula, acha o terceiro."""
    nome, cima, baixo, funcao, inversa, conhecidos = RAZOES[modo]
    dados = {k: medidas[k] for k in ("θ", cima, baixo) if medidas[k] is not None}
    if len(dados) != 2:
        raise ErroCalculo(f"Preencha exatamente 2 dos 3 valores: θ, {cima} e {baixo}.")
    _validar_lados(dados.get(cima), dados.get(baixo))
    _validar_angulos(90, dados.get("θ"))
    formula = f"{nome} θ = {cima} / {baixo}"
    passos = [formula]
    if "θ" not in dados:
        x, y = dados[cima], dados[baixo]
        if baixo == "h" and x >= y:
            raise ErroCalculo("A hipotenusa deve ser maior que os catetos.")
        angulo = degrees(inversa(x / y))
        resultado = f"θ = {numero(angulo)}°"
        passos += [f"{nome} θ = {numero(x)} / {numero(y)} = {numero(x / y)}", f"O ângulo agudo com {'essa' if nome == 'tg' else 'esse'} {modo}: {resultado}"]
    else:
        angulo = dados["θ"]
        valor, g = funcao(radians(angulo)), f"{numero(angulo)}°"
        conhecido = conhecidos.get(angulo)
        passos.append(f"{nome} {g} = " + (f"{conhecido} = {numero(valor)}" if conhecido and conhecido != "1" else numero(valor)))
        if cima in dados:
            y = dados[cima] / valor
            passos.append(f"{baixo} = {cima} / {nome} θ = {numero(dados[cima])} / {numero(valor)} = {numero(y)}")
            x, resultado = dados[cima], f"{baixo} = {numero(y)}"
        else:
            y = dados[baixo]
            x = y * valor
            passos.append(f"{cima} = {baixo}·{nome} θ = {numero(y)}·{numero(valor)} = {numero(x)}")
            resultado = f"{cima} = {numero(x)}"
    s, c = sin(radians(angulo)), cos(radians(angulo))
    h = y if baixo == "h" else hypot(x, y)
    return Resposta(
        materia="matematica", titulo=f"Triângulo retângulo: {modo}", resultado=resultado, formula=formula,
        dados={k: f"{numero(v)}°" if k == "θ" else numero(v) for k, v in dados.items()}, passos=passos,
        explicacao={
            "seno": "Use quando o problema envolve o ângulo, o cateto em frente a ele e a hipotenusa.",
            "cosseno": "Use quando o problema envolve o ângulo, o cateto ao lado dele e a hipotenusa.",
            "tangente": "Use quando o problema envolve o ângulo e os dois catetos, como a altura de um prédio e a distância até ele.",
        }[modo],
        valores=_todas_as_medidas(h * s, h * c, h),
    )


def _medidas_pelo_angulo(v: dict[str, float], angulo: float, guardar) -> None:
    """Com θ e uma medida: acha a hipotenusa e, dela, os catetos e as projeções."""
    s, c, g = sin(radians(angulo)), cos(radians(angulo)), f"{numero(angulo)}°"
    if "h" not in v:
        (dada, x), = v.items()
        razao, conta = {
            "a": (s, f"De sen θ = a / h: h = {numero(x)} / sen {g}"),
            "b": (c, f"De cos θ = b / h: h = {numero(x)} / cos {g}"),
            "m": (s * s, f"Como a = h·sen θ e a² = h·m, m = h·(sen θ)²: h = {numero(x)} / (sen {g})²"),
            "n": (c * c, f"Como b = h·cos θ e b² = h·n, n = h·(cos θ)²: h = {numero(x)} / (cos {g})²"),
            "altura": (s * c, f"Como h·altura = a·b, altura = h·sen θ·cos θ: h = {numero(x)} / (sen {g}·cos {g})"),
        }[dada]
        guardar("h", x / razao, conta)
    h = v["h"]
    if "a" not in v:
        guardar("a", h * s, f"sen θ = a / h, então a = h·sen {g} = {numero(h)}·{numero(s)}")
    if "b" not in v:
        guardar("b", h * c, f"cos θ = b / h, então b = h·cos {g} = {numero(h)}·{numero(c)}")
    if "m" not in v:
        guardar("m", h * s * s, f"De a² = h·m: m = {numero(v['a'])}² / {numero(h)}")
    if "n" not in v:
        guardar("n", h * c * c, f"De b² = h·n: n = {numero(v['b'])}² / {numero(h)}")


def _hipotenusa_e_projecao(v: dict[str, float], guardar) -> None:
    """Com duas medidas: acha primeiro a hipotenusa e a projeção m; o resto sai delas."""
    def t(nome: str) -> str:
        return numero(v[nome])

    if "h" not in v:
        if {"a", "b"} <= v.keys():
            guardar("h", hypot(v["a"], v["b"]), f"Pitágoras: h² = a² + b², então h = √({t('a')}² + {t('b')}²)")
        elif {"m", "n"} <= v.keys():
            guardar("h", v["m"] + v["n"], f"h = m + n = {t('m')} + {t('n')}")
        else:
            for cateto, proj, outra in (("a", "m", "n"), ("b", "n", "m")):
                if {cateto, proj} <= v.keys():
                    guardar("h", v[cateto] ** 2 / v[proj], f"De {cateto}² = h·{proj}: h = {t(cateto)}² / {t(proj)}")
                elif {"altura", proj} <= v.keys():
                    guardar(outra, v["altura"] ** 2 / v[proj], f"De altura² = m·n: {outra} = {t('altura')}² / {t(proj)}")
                    guardar("h", v["m"] + v["n"], f"h = m + n = {t('m')} + {t('n')}")
                elif {"altura", cateto} <= v.keys():
                    x, y = v[cateto], v["altura"]
                    guardar(proj, sqrt(max(0, x * x - y * y)), f"Pitágoras no triângulo menor: {proj} = √({cateto}² - altura²) = √({t(cateto)}² - {t('altura')}²)")
                    guardar("h", x * x / v[proj], f"De {cateto}² = h·{proj}: h = {t(cateto)}² / {t(proj)}")
                elif {cateto, outra} <= v.keys():
                    x, y = v[cateto], v[outra]
                    guardar(proj, 2 * x * x / (y + sqrt(y * y + 4 * x * x)), f"De {cateto}² = ({proj} + {outra})·{proj}: {proj}² + {numero(y)}·{proj} - {numero(x * x)} = 0, com raiz positiva {proj}")
                    guardar("h", v[proj] + y, f"h = m + n = {t('m')} + {t('n')}")
                if "h" in v:
                    break
    h = v["h"]
    if "m" not in v:
        if "n" in v:
            guardar("m", h - v["n"], f"m = h - n = {numero(h)} - {t('n')}")
        elif "a" in v:
            guardar("m", v["a"] ** 2 / h, f"De a² = h·m: m = {t('a')}² / {numero(h)}")
        elif "b" in v:
            guardar("n", v["b"] ** 2 / h, f"De b² = h·n: n = {t('b')}² / {numero(h)}")
            guardar("m", h - v["n"], f"m = h - n = {numero(h)} - {t('n')}")
        else:
            y = v["altura"]
            delta = h * h - 4 * y * y
            if delta < 0:
                raise ErroCalculo("A altura não pode passar da metade da hipotenusa.")
            guardar("m", (h + sqrt(delta)) / 2, f"m + n = h e m·n = altura²: m é a maior raiz de x² - {numero(h)}·x + {numero(y * y)} = 0, m")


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
        resultado="; ".join(f"{k} = {v}" for k, v in todos.items() if k not in dados),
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
        if fracao(menor) + fracao(medio) <= fracao(maior):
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


def resolver_senos(
    a: float | None = None, angulo_a: float | None = None, angulo_b: float | None = None,
    b: float | None = None, c: float | None = None, angulo_c: float | None = None,
) -> Resposta:
    """Recebe 3 dos 6 valores: um lado e dois ângulos, ou dois lados e o ângulo em frente a um deles."""
    lados = {"a": a, "b": b, "c": c}
    angulos = {"A": angulo_a, "B": angulo_b, "C": angulo_c}
    l = {k: v for k, v in lados.items() if v is not None}
    g = {k: v for k, v in angulos.items() if v is not None}
    if len(l) + len(g) != 3:
        raise ErroCalculo("Preencha exatamente 3 dos 6 valores: um lado e dois ângulos, ou dois lados e o ângulo em frente a um deles.")
    if not l:
        raise ErroCalculo("Só com os ângulos não dá para achar o tamanho dos lados. Informe pelo menos um lado.")
    if not g:
        raise ErroCalculo("Com os três lados, use a lei dos cossenos.")
    _validar_lados(*l.values())
    _validar_angulos(180, *g.values())
    dados = {**{k: numero(v) for k, v in l.items()}, **{k: f"{numero(v)}°" for k, v in g.items()}}
    lei = "Lei dos senos: a / sen A = b / sen B = c / sen C"

    def terceiro(conhecidos: dict[str, float]) -> tuple[dict[str, float], str]:
        falta = next(k for k in "ABC" if k not in conhecidos)
        valor = 180 - sum(conhecidos.values())
        return conhecidos | {falta: valor}, f"{falta} = 180° - " + " - ".join(f"{numero(v)}°" for v in conhecidos.values()) + f" = {numero(valor)}°"

    def achar_lados(todos: dict[str, float], base: str) -> tuple[dict[str, float], list[str]]:
        """Os lados que faltam, a partir do lado `base` e do ângulo em frente a ele."""
        x, sx = l[base], sin(radians(todos[base.upper()]))
        achados, contas = dict(l), []
        for lado in "abc":
            if lado not in l:
                s = sin(radians(todos[lado.upper()]))
                achados[lado] = x * s / sx
                contas.append(
                    f"{lado} = {base}·sen {lado.upper()} / sen {base.upper()} = {numero(x)}·{numero(s)} / {numero(sx)} = {numero(achados[lado])}"
                )
        return achados, contas

    def responder(todos: dict[str, float], achados: dict[str, float], passos: list[str]) -> Resposta:
        return _responder_triangulo(
            "Lei dos senos", "a / sen A = b / sen B = c / sen C", dados, passos,
            tuple(achados[k] for k in "abc"), tuple(todos[k] for k in "ABC"),
        )

    if len(g) == 2:
        if sum(g.values()) >= 180:
            raise ErroCalculo("A soma de dois ângulos de um triângulo deve ser menor que 180°.")
        todos, conta = terceiro(g)
        achados, contas = achar_lados(todos, next(iter(l)))
        return responder(todos, achados, [conta, lei, *contas])

    (angulo, valor), = g.items()
    base = angulo.lower()
    if base not in l:
        raise ErroCalculo(f"O ângulo {angulo} fica entre os dois lados informados. Nesse caso, use a lei dos cossenos.")
    outro = next(k for k in l if k != base)
    seno = l[outro] * sin(radians(valor)) / l[base]
    if seno > 1 + 1e-12:
        raise ErroCalculo("Não existe triângulo com esses valores: o seno de um ângulo passaria de 1.")
    # Perto de 1, um erro na 16ª casa do seno viraria um segundo triângulo quase igual ao primeiro.
    agudo = 90.0 if seno > 1 - 1e-12 else degrees(asin(seno))
    # O seno é o mesmo para o ângulo agudo e para o suplemento dele: pode haver dois triângulos.
    candidatos = [agudo] if 90 - agudo < 1e-6 else [agudo, 180 - agudo]
    validos = [x for x in candidatos if valor + x < 180 - 1e-6]
    if not validos:
        raise ErroCalculo("Não existe triângulo com esses valores.")
    nome = outro.upper()
    comeco = [lei, f"sen {nome} = {outro}·sen {angulo} / {base} = {numero(l[outro])}·{numero(sin(radians(valor)))} / {numero(l[base])} = {numero(seno)}"]
    respostas = []
    for x in validos:
        todos, conta = terceiro({angulo: valor, nome: x})
        achados, contas = achar_lados(todos, base)
        respostas.append(responder(todos, achados, [f"{nome} = {numero(x)}°", conta, *contas]))
    if len(respostas) == 1:
        return respostas[0].model_copy(update={"passos": [*comeco, *respostas[0].passos]})
    comeco.append(f"Dois ângulos têm esse seno: {numero(validos[0])}° e 180° - {numero(validos[0])}° = {numero(validos[1])}°. Os dois servem")
    return respostas[0].model_copy(update={
        "resultado": "; ".join(f"{i}ª solução: {r.resultado}" for i, r in enumerate(respostas, 1)),
        "passos": [*comeco, *(f"{i}ª solução: {p}" for i, r in enumerate(respostas, 1) for p in r.passos)],
        "explicacao": "Com dois lados e um ângulo que não fica entre eles, pode haver dois triângulos diferentes. Use o enunciado para escolher.",
        "valores": respostas[0].valores | {"segunda_solucao": respostas[1].valores},
    })
