"""Ângulos, semelhança, simetria, relação de Euler e relações métricas no triângulo retângulo."""

from math import isfinite, radians, sqrt
from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import exato, numero, para_float
from app.comum.modelos import ErroCalculo, Lista, Numero, Resposta
from app.comum.validacao import exigir_positivos
from app.matematica.texto import fracao

n = numero
Contagem = Annotated[int, Field(ge=1, le=10**6)]


def _tipo_de_angulo(g: float) -> str:
    for limite, abaixo, igual in ((90, "agudo", "reto"), (180, "obtuso", "raso"), (360, "reentrante", "de uma volta")):
        if g < limite:
            return abaixo
        if g == limite:
            return igual
    raise ErroCalculo("O ângulo deve ser maior que 0° e no máximo 360°.")


def resolver_angulos(angulo: Numero) -> Resposta:
    if not 0 < angulo <= 360:
        raise ErroCalculo("O ângulo deve ser maior que 0° e no máximo 360°.")
    tipo, g, valores = _tipo_de_angulo(angulo), fracao(angulo), {"radianos": radians(angulo)}
    passos, resultado = [f"{n(angulo)}° é um ângulo {tipo}"], [f"Ângulo {tipo}"]
    for nome, total in (("complemento", 90), ("suplemento", 180), ("replemento", 360)):
        if g <= total:
            falta = total - g
            valores[nome] = float(falta)
            passos.append(f"{nome.capitalize()}: {total}° - {n(angulo)}° = {n(falta)}°")
            resultado.append(f"{nome} = {n(falta)}°")
        else:
            passos.append(f"Não tem {nome}, porque passa de {total}°")
    parte = g / 180
    cima = "π" if parte.numerator == 1 else f"{parte.numerator}·π"
    texto = cima if parte.denominator == 1 else f"{cima} / {parte.denominator}"
    passos.append(f"Em radianos: {n(angulo)}·π / 180 = {texto} = {n(radians(angulo))} rad")
    return Resposta(
        materia="matematica", titulo="Ângulos", resultado="; ".join(resultado),
        formula="complemento = 90° - x; suplemento = 180° - x; replemento = 360° - x", dados={"x": f"{n(angulo)}°"}, passos=passos,
        explicacao=(
            "Ângulos complementares somam 90°, e suplementares, 180°. "
            "Quando uma reta corta duas paralelas, os oito ângulos formados têm só dois valores, que são suplementares entre si."
        ),
        valores=valores,
    )


def resolver_semelhanca(
    lado1: Numero, lado2: Numero, outro_lado: Numero | None = None, area1: Numero | None = None
) -> Resposta:
    """lado1 e lado2 são correspondentes, no triângulo 1 e no triângulo 2."""
    exigir_positivos(**{"lado do triângulo 1": lado1, "lado do triângulo 2": lado2, "outro lado": outro_lado, "área": area1})
    k = fracao(lado2) / fracao(lado1)
    resultado, valores = [f"k = {exato(k)}"], {"k": para_float(k)}
    dados = {"lado 1": n(lado1), "lado 2": n(lado2)}
    passos = [f"Razão de semelhança: k = {n(lado2)} / {n(lado1)} = {exato(k)}"]
    if k == 1:
        passos.append("Como k = 1, os triângulos são congruentes: têm os mesmos lados e os mesmos ângulos")
    if outro_lado is not None:
        x = k * fracao(outro_lado)
        dados["outro lado de 1"] = n(outro_lado)
        passos.append(f"Lado correspondente no triângulo 2: {n(outro_lado)}·{n(lado2)} / {n(lado1)} = {exato(x)}")
        resultado.append(f"lado correspondente = {exato(x)}")
        valores["lado"] = para_float(x)
    passos.append(f"Os perímetros têm a razão k = {exato(k)}, e as áreas, k² = {exato(k * k)}")
    if area1 is not None:
        area = k * k * fracao(area1)
        dados["área de 1"] = n(area1)
        passos.append(f"Área do triângulo 2: {n(area1)}·k² = {exato(area)}")
        resultado.append(f"área 2 = {exato(area)}")
        valores["area"] = para_float(area)
    return Resposta(
        materia="matematica", titulo="Semelhança de triângulos", resultado="; ".join(resultado),
        formula="k = lado 2 / lado 1; área 2 = k²·área 1", dados=dados, passos=passos,
        explicacao=(
            "Dois triângulos são semelhantes quando têm dois ângulos iguais: a forma é a mesma e os lados são proporcionais. "
            "É assim que se mede a altura de um prédio pela sombra."
        ),
        valores=valores,
    )


SIMETRIAS = {
    "eixo_x": ("ao eixo x", "(x; y) → (x; -y)", lambda x, y: (x, -y), "O eixo x funciona como um espelho: só o y troca de sinal."),
    "eixo_y": ("ao eixo y", "(x; y) → (-x; y)", lambda x, y: (-x, y), "O eixo y funciona como um espelho: só o x troca de sinal."),
    "origem": ("à origem", "(x; y) → (-x; -y)", lambda x, y: (-x, -y), "É a simetria central, igual a girar a figura 180° em torno da origem."),
    "bissetriz": ("à reta y = x", "(x; y) → (y; x)", lambda x, y: (y, x), "As coordenadas trocam de lugar. É a simetria entre o gráfico de uma função e o da sua inversa."),
}


def resolver_simetria(tipo: Literal["eixo_x", "eixo_y", "origem", "bissetriz"], xs: Lista, ys: Lista) -> Resposta:
    if len(xs) != len(ys):
        raise ErroCalculo("Cada ponto precisa de um x e de um y, na mesma ordem.")
    nome, formula, refletir, explicacao = SIMETRIAS[tipo]

    def ponto(x: float, y: float) -> str:
        return f"({n(x)}; {n(y)})"

    novos = [tuple(v + 0.0 for v in refletir(x, y)) for x, y in zip(xs, ys)]
    letras = "ABCDEFGHIJKLMNOPQRST"
    return Resposta(
        materia="matematica", titulo=f"Simetria em relação {nome}",
        resultado=", ".join(f"{l}' = {ponto(*p)}" for l, p in zip(letras, novos)), formula=formula,
        dados={l: ponto(x, y) for l, x, y in zip(letras, xs, ys)},
        passos=[f"Regra: {formula}", *(f"{l} = {ponto(x, y)} → {l}' = {ponto(*p)}" for l, x, y, p in zip(letras, xs, ys, novos))],
        explicacao=f"{explicacao} A figura refletida tem os mesmos lados, os mesmos ângulos e a mesma área.",
        valores={"pontos": [list(p) for p in novos]},
    )


def resolver_euler(vertices: Contagem | None = None, arestas: Contagem | None = None, faces: Contagem | None = None) -> Resposta:
    if [vertices, arestas, faces].count(None) != 1:
        raise ErroCalculo("Informe exatamente 2 destes 3 dados: vértices, arestas e faces.")
    dados = {k: str(v) for k, v in {"V": vertices, "A": arestas, "F": faces}.items() if v is not None}
    if vertices is None:
        vertices = 2 + arestas - faces
        resultado, conta = f"V = {vertices}", f"V = 2 + A - F = 2 + {arestas} - {faces} = {vertices}"
    elif arestas is None:
        arestas = vertices + faces - 2
        resultado, conta = f"A = {arestas}", f"A = V + F - 2 = {vertices} + {faces} - 2 = {arestas}"
    else:
        faces = 2 + arestas - vertices
        resultado, conta = f"F = {faces}", f"F = 2 + A - V = 2 + {arestas} - {vertices} = {faces}"
    # Cada face tem 3 arestas ou mais, e de cada vértice saem 3 ou mais.
    if vertices < 4 or faces < 4 or 2 * arestas < 3 * max(vertices, faces):
        raise ErroCalculo("Não existe poliedro convexo com esses números. Confira os dados.")
    soma = 360 * (vertices - 2)
    return Resposta(
        materia="matematica", titulo="Relação de Euler", resultado=resultado, formula="V - A + F = 2", dados=dados,
        passos=[conta, f"Soma dos ângulos de todas as faces: 360°·(V - 2) = 360°·({vertices} - 2) = {n(soma)}°"],
        explicacao="Vale para todo poliedro convexo. Para contar as arestas, some os lados de todas as faces e divida por 2, porque cada aresta pertence a duas faces.",
        valores={"vertices": vertices, "arestas": arestas, "faces": faces, "soma_dos_angulos": soma},
    )


def resolver_relacoes_metricas(
    a: Numero | None = None, b: Numero | None = None, c: Numero | None = None,
    h: Numero | None = None, projecao_b: Numero | None = None, projecao_c: Numero | None = None,
) -> Resposta:
    """a é a hipotenusa; nas fórmulas, as projeções dos catetos b e c são m e n."""
    m, p = projecao_b, projecao_c
    medidas = {"a": a, "b": b, "c": c, "h": h, "m": m, "n": p}
    v = {k: x for k, x in medidas.items() if x is not None}
    if len(v) != 2:
        raise ErroCalculo("Informe exatamente 2 das 6 medidas.")
    exigir_positivos(**v)
    dados, passos = {k: n(x) for k, x in v.items()}, []

    def guardar(nome: str, valor: float, conta: str) -> None:
        if not (isfinite(valor) and valor > 1e-12):
            raise ErroCalculo("Não existe triângulo retângulo com essas medidas. A hipotenusa é o maior lado, e a altura é menor que os catetos.")
        v[nome] = valor
        passos.append(f"{conta} = {n(valor)}")

    # Primeiro a hipotenusa e a projeção m; o resto sai delas.
    if "a" not in v:
        if {"b", "c"} <= v.keys():
            guardar("a", sqrt(b * b + c * c), f"Pitágoras: a = √(b² + c²) = √({n(b)}² + {n(c)}²)")
        elif {"m", "n"} <= v.keys():
            guardar("a", m + p, f"a = m + n = {n(m)} + {n(p)}")
        else:
            for cateto, proj, outra in (("b", "m", "n"), ("c", "n", "m")):
                if {cateto, proj} <= v.keys():
                    x, y = v[cateto], v[proj]
                    guardar("a", x * x / y, f"De {cateto}² = a·{proj}: a = {n(x)}² / {n(y)}")
                elif {"h", proj} <= v.keys():
                    x, y = h, v[proj]
                    guardar(outra, x * x / y, f"De h² = m·n: {outra} = {n(x)}² / {n(y)}")
                    guardar("a", y + v[outra], f"a = m + n = {n(y)} + {n(v[outra])}")
                elif {"h", cateto} <= v.keys():
                    x = v[cateto]
                    guardar(proj, sqrt(max(0, x * x - h * h)), f"Pitágoras no triângulo menor: {proj} = √({cateto}² - h²) = √({n(x)}² - {n(h)}²)")
                    guardar("a", x * x / v[proj], f"De {cateto}² = a·{proj}: a = {n(x)}² / {n(v[proj])}")
                elif {cateto, outra} <= v.keys():
                    x, y = v[cateto], v[outra]
                    guardar(proj, 2 * x * x / (y + sqrt(y * y + 4 * x * x)), f"De {cateto}² = ({proj} + {outra})·{proj}: {proj}² + {n(y)}·{proj} - {n(x * x)} = 0, com raiz positiva {proj}")
                    guardar("a", v[proj] + y, f"a = m + n = {n(v[proj])} + {n(y)}")
                if "a" in v:
                    break
    a = v["a"]
    if "m" not in v:
        if "n" in v:
            guardar("m", a - v["n"], f"m = a - n = {n(a)} - {n(v['n'])}")
        elif "b" in v:
            guardar("m", v["b"] ** 2 / a, f"De b² = a·m: m = {n(v['b'])}² / {n(a)}")
        elif "c" in v:
            guardar("n", v["c"] ** 2 / a, f"De c² = a·n: n = {n(v['c'])}² / {n(a)}")
            guardar("m", a - v["n"], f"m = a - n = {n(a)} - {n(v['n'])}")
        else:
            delta = a * a - 4 * h * h
            if delta < 0:
                raise ErroCalculo("A altura não pode passar da metade da hipotenusa.")
            guardar("m", (a + sqrt(delta)) / 2, f"m + n = a e m·n = h²: m é a maior raiz de x² - {n(a)}·x + {n(h * h)} = 0, m")
    if "n" not in v:
        guardar("n", a - v["m"], f"n = a - m = {n(a)} - {n(v['m'])}")
    if "b" not in v:
        guardar("b", sqrt(a * v["m"]), f"De b² = a·m: b = √({n(a)}·{n(v['m'])})")
    if "c" not in v:
        guardar("c", sqrt(a * v["n"]), f"De c² = a·n: c = √({n(a)}·{n(v['n'])})")
    if "h" not in v:
        guardar("h", v["b"] * v["c"] / a, f"De a·h = b·c: h = {n(v['b'])}·{n(v['c'])} / {n(a)}")
    return Resposta(
        materia="matematica", titulo="Relações métricas no triângulo retângulo",
        resultado="; ".join(f"{k} = {n(v[k])}" for k in medidas if k not in dados),
        formula="b² = a·m; c² = a·n; h² = m·n; a·h = b·c; a = m + n", dados=dados, passos=passos,
        explicacao=(
            "A altura relativa à hipotenusa divide o triângulo em dois menores, semelhantes a ele: todas as relações vêm dessa semelhança. "
            "m é a projeção do cateto b sobre a hipotenusa, e n, a do cateto c."
        ),
        valores={k: v[k] for k in medidas},
    )
