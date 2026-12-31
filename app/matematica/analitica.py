"""Retas, circunferências e cônicas no plano cartesiano."""

from typing import Literal

from app.comum.formato import exato, numero, para_float
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.comum.validacao import exigir_positivos
from app.matematica.texto import fracao, par_exato, raiz, soma


def _reta(a, b, c) -> str:
    return soma([(a, "x"), (b, "y"), (c, "")]) + " = 0"


def _menos(letra: str, valor) -> str:
    """(x - 2)², (x + 2)² ou x²."""
    return f"{letra}²" if valor == 0 else f"({soma([(fracao(1), letra), (-valor, '')])})²"


def resolver_ponto_reta(a: Numero, b: Numero, c: Numero, x0: Numero, y0: Numero) -> Resposta:
    if a == b == 0:
        raise ErroCalculo("Os coeficientes a e b não podem ser zero ao mesmo tempo: não haveria reta.")
    fa, fb, fc, fx, fy = map(fracao, (a, b, c, x0, y0))
    cima, dentro = fa * fx + fb * fy + fc, fa**2 + fb**2
    baixo, texto_baixo = raiz(dentro)
    d = para_float(abs(cima)) / baixo
    p = par_exato
    return Resposta(
        materia="matematica",
        titulo="Distância de ponto a reta",
        resultado=f"d = {numero(d)}",
        formula="d = (|a·x₀ + b·y₀ + c|) / √(a² + b²)",
        dados={"reta": _reta(fa, fb, fc), "ponto": f"({exato(fx)}; {exato(fy)})"},
        passos=[
            f"Trocando x e y pelo ponto: {p(fa)}·{p(fx)} + {p(fb)}·{p(fy)} + {p(fc)} = {exato(cima)}",
            f"√(a² + b²) = √({p(fa)}² + {p(fb)}²) = √{numero(dentro)} = {texto_baixo}",
            f"d = {exato(abs(cima)) if '/' not in exato(cima) else numero(abs(cima))} / {numero(baixo)} = {numero(d)}",
        ],
        explicacao="Use, por exemplo, para achar a altura de um triângulo a partir dos vértices."
        + (" Como deu zero, o ponto pertence à reta." if cima == 0 else ""),
        valores={"distancia": d},
    )


def resolver_retas(a1: Numero, b1: Numero, c1: Numero, a2: Numero, b2: Numero, c2: Numero) -> Resposta:
    if a1 == b1 == 0 or a2 == b2 == 0:
        raise ErroCalculo("Em cada reta, a e b não podem ser zero ao mesmo tempo.")
    fa1, fb1, fc1, fa2, fb2, fc2 = map(fracao, (a1, b1, c1, a2, b2, c2))
    p = par_exato
    det = fa1 * fb2 - fa2 * fb1
    escalar = fa1 * fa2 + fb1 * fb2
    passos = [f"D = a₁·b₂ - a₂·b₁ = {p(fa1)}·{p(fb2)} - {p(fa2)}·{p(fb1)} = {exato(det)}"]
    valores: dict = {"determinante": para_float(det), "perpendiculares": escalar == 0}
    if det:
        x, y = (fb1 * fc2 - fb2 * fc1) / det, (fc1 * fa2 - fc2 * fa1) / det
        posicao = "perpendiculares" if escalar == 0 else "concorrentes"
        ponto = f"({exato(x)}; {exato(y)})"
        passos += [
            "Como D não é zero, as retas se cruzam em um ponto",
            f"x = (b₁·c₂ - b₂·c₁) / D = {exato(x)}",
            f"y = (c₁·a₂ - c₂·a₁) / D = {exato(y)}",
            f"a₁·a₂ + b₁·b₂ = {p(fa1)}·{p(fa2)} + {p(fb1)}·{p(fb2)} = {exato(escalar)}: "
            + ("deu zero, formam 90°" if escalar == 0 else "não deu zero, não são perpendiculares"),
        ]
        resultado = f"Retas {posicao}; ponto de encontro: {ponto}"
        valores["ponto"] = [para_float(x), para_float(y)]
    else:
        iguais = fa1 * fc2 == fa2 * fc1 and fb1 * fc2 == fb2 * fc1
        posicao = "coincidentes" if iguais else "paralelas"
        passos.append("Como D = 0, as retas têm a mesma inclinação")
        passos.append("Os termos c seguem a mesma proporção: é a mesma reta" if iguais else "Os termos c não seguem a mesma proporção: são retas diferentes")
        resultado = "Retas coincidentes: são a mesma reta" if iguais else "Retas paralelas: nunca se cruzam"
    valores["posicao"] = posicao
    return Resposta(
        materia="matematica",
        titulo="Posição entre duas retas",
        resultado=resultado,
        formula="D = a₁·b₂ - a₂·b₁; perpendiculares quando a₁·a₂ + b₁·b₂ = 0",
        dados={"reta 1": _reta(fa1, fb1, fc1), "reta 2": _reta(fa2, fb2, fc2)},
        passos=passos,
        explicacao={
            "paralelas": "Nenhum ponto está nas duas retas, por isso o sistema formado pelas duas equações não tem solução.",
            "coincidentes": "Todo ponto de uma está na outra, por isso o sistema formado pelas duas equações tem infinitas soluções.",
        }.get(posicao, "O ponto de encontro atende às duas equações ao mesmo tempo, por isso é a solução do sistema formado por elas."),
        valores=valores,
    )


def resolver_reta_por_ponto(a: Numero, b: Numero, c: Numero, x0: Numero, y0: Numero) -> Resposta:
    """Retas que passam por (x₀; y₀), uma paralela e outra perpendicular à reta dada."""
    if a == b == 0:
        raise ErroCalculo("Os coeficientes a e b não podem ser zero ao mesmo tempo: não haveria reta.")
    fa, fb, fc, fx, fy = map(fracao, (a, b, c, x0, y0))
    p = par_exato
    k, q = -(fa * fx + fb * fy), -(fb * fx - fa * fy)
    paralela, perpendicular = _reta(fa, fb, k), _reta(fb, -fa, q)
    na_reta = k == fc
    if fb:
        m = -fa / fb
        inclinacao = f"Coeficiente angular da reta dada: m = -a / b = {exato(m)}"
        inclinacao += f". O da perpendicular é -1 / m = {exato(-1 / m)}" if m else ". A perpendicular é vertical"
    else:
        inclinacao = "A reta dada é vertical, e a perpendicular é horizontal"
    return Resposta(
        materia="matematica",
        titulo="Paralela e perpendicular por um ponto",
        resultado=f"{'O ponto já está na reta' if na_reta else f'Paralela: {paralela}'}; perpendicular: {perpendicular}",
        formula="paralela: a·x + b·y + k = 0; perpendicular: b·x - a·y + q = 0",
        dados={"reta": _reta(fa, fb, fc), "ponto": f"({exato(fx)}; {exato(fy)})"},
        passos=[
            inclinacao,
            f"A paralela mantém a e b. Com o ponto: k = -(a·x₀ + b·y₀) = -({p(fa)}·{p(fx)} + {p(fb)}·{p(fy)}) = {exato(k)}",
            f"Paralela: {paralela}" + (", que é a própria reta dada" if na_reta else ""),
            f"A perpendicular troca a e b de lugar e inverte um sinal: q = -(b·x₀ - a·y₀) = -({p(fb)}·{p(fx)} - {p(fa)}·{p(fy)}) = {exato(q)}",
            f"Perpendicular: {perpendicular}",
        ],
        explicacao="Retas paralelas têm o mesmo coeficiente angular. Nas perpendiculares, o produto dos coeficientes angulares é -1.",
        valores={
            "paralela": [para_float(v) for v in (fa, fb, k)],
            "perpendicular": [para_float(v) for v in (fb, -fa, q)],
        },
    )


def resolver_circunferencia(
    forma: Literal["centro", "geral"],
    xc: Numero | None = None,
    yc: Numero | None = None,
    raio: Numero | None = None,
    d: Numero | None = None,
    e: Numero | None = None,
    f: Numero | None = None,
) -> Resposta:
    """Do centro e do raio para a equação, ou de x² + y² + D·x + E·y + F = 0 para o centro e o raio."""
    um = fracao(1)
    if forma == "centro":
        if None in (xc, yc, raio):
            raise ErroCalculo("Informe as duas coordenadas do centro e o raio.")
        exigir_positivos(raio=raio)
        x, y, r2 = fracao(xc), fracao(yc), fracao(raio) ** 2
        fd, fe, ff = -2 * x, -2 * y, x**2 + y**2 - r2
        dados = {"centro": f"({exato(x)}; {exato(y)})", "raio": numero(raio)}
    else:
        if None in (d, e, f):
            raise ErroCalculo("Informe D, E e F. Se um termo não aparece na equação, use 0.")
        fd, fe, ff = fracao(d), fracao(e), fracao(f)
        x, y = -fd / 2, -fe / 2
        r2 = x**2 + y**2 - ff
        dados = {"D": exato(fd), "E": exato(fe), "F": exato(ff)}
        if r2 <= 0:
            raise ErroCalculo(
                "Essa equação representa um único ponto, não uma circunferência." if r2 == 0
                else "Essa equação não representa uma circunferência: r² seria negativo."
            )
    r, texto_r = raiz(r2)
    centro = f"({exato(x)}; {exato(y)})"
    reduzida = f"{_menos('x', x)} + {_menos('y', y)} = {exato(r2)}"
    geral = soma([(um, "x²"), (um, "y²"), (fd, "x"), (fe, "y"), (ff, "")]) + " = 0"
    p = par_exato
    if forma == "centro":
        passos = [
            f"Equação reduzida, (x - xc)² + (y - yc)² = r²: {reduzida}",
            f"D = -2·xc = {exato(fd)}",
            f"E = -2·yc = {exato(fe)}",
            f"F = xc² + yc² - r² = {p(x)}² + {p(y)}² - {exato(r2)} = {exato(ff)}",
            f"Equação geral: {geral}",
        ]
    else:
        passos = [
            f"xc = -D / 2 = {exato(x)}",
            f"yc = -E / 2 = {exato(y)}",
            f"r² = xc² + yc² - F = {p(x)}² + {p(y)}² - {p(ff)} = {exato(r2)}",
            f"r = √{p(r2)} = {texto_r}",
            f"Equação reduzida: {reduzida}",
        ]
    return Resposta(
        materia="matematica",
        titulo="Circunferência",
        resultado=f"Centro {centro}; raio = {texto_r}; {f'equação geral: {geral}' if forma == 'centro' else f'equação reduzida: {reduzida}'}",
        formula="Equação reduzida: (x - xc)² + (y - yc)² = r²; equação geral: x² + y² + D·x + E·y + F = 0",
        dados=dados,
        passos=passos,
        explicacao="A equação reduzida é o teorema de Pitágoras aplicado à distância entre o centro e um ponto (x; y) da curva.",
        valores={"centro": [para_float(x), para_float(y)], "raio": r, "geral": [para_float(v) for v in (fd, fe, ff)]},
    )


def resolver_conica(
    curva: Literal["elipse", "hiperbole", "parabola"],
    a: Numero | None = None,
    b: Numero | None = None,
    p: Numero | None = None,
) -> Resposta:
    """Centro (ou vértice) na origem. Hipérbole com focos no eixo x e parábola y² = 2·p·x."""
    um = fracao(1)
    if curva == "parabola":
        if p is None or p == 0:
            raise ErroCalculo("Informe o parâmetro p, diferente de zero.")
        fp = fracao(p)
        foco = fp / 2
        diretriz = f"x = {exato(-foco)}"
        lado = "direita" if p > 0 else "esquerda"
        return Resposta(
            materia="matematica",
            titulo="Parábola",
            resultado=f"y² = {soma([(2 * fp, 'x')])}; foco: ({exato(foco)}; 0); diretriz: {diretriz}",
            formula="y² = 2·p·x; foco: (p/2; 0); diretriz: x = -p/2",
            dados={"p": exato(fp)},
            passos=[
                f"y² = 2·{par_exato(fp)}·x = {soma([(2 * fp, 'x')])}",
                f"Foco: p / 2 = {exato(foco)}, no ponto ({exato(foco)}; 0)",
                f"Diretriz: a reta {diretriz}",
            ],
            explicacao=f"A parábola se abre para o lado do foco, aqui para a {lado}.",
            valores={"foco": [para_float(foco), 0.0], "diretriz": para_float(-foco)},
        )
    if a is None or b is None:
        raise ErroCalculo("Informe a e b.")
    exigir_positivos(a=a, b=b)
    fa2, fb2 = fracao(a) ** 2, fracao(b) ** 2
    if curva == "hiperbole":
        c2, maior, no_x = fa2 + fb2, a, True
        conta = f"c² = a² + b² = {numero(fa2)} + {numero(fb2)} = {numero(c2)}"
        nome, sinal = "Hipérbole", "-"
        explicacao = "A diferença entre as distâncias de um ponto aos focos vale 2·a. A excentricidade é maior que 1."
    else:
        no_x, maior = a >= b, max(a, b)
        c2 = abs(fa2 - fb2)
        conta = (
            ("Os dois semieixos são iguais: " if a == b else f"O maior semieixo está no eixo {'x' if no_x else 'y'}: ") +
            f"c² = {numero(max(fa2, fb2))} - {numero(min(fa2, fb2))} = {numero(c2)}"
        )
        nome, sinal = "Elipse", "+"
        explicacao = (
            "Com a = b, os focos se juntam no centro e a elipse é uma circunferência." if a == b
            else "A soma das distâncias de um ponto aos focos é igual ao eixo maior. A excentricidade fica entre 0 e 1: quanto maior, mais achatada."
        )
    c, texto_c = raiz(c2)
    exc = c / maior
    focos = [f"({texto_c}; 0)", f"(-{texto_c}; 0)"] if no_x else [f"(0; {texto_c})", f"(0; -{texto_c})"]
    if c == 0:
        focos = ["(0; 0)"]
    passos = [
        f"Equação: x² / {numero(fa2)} {sinal} y² / {numero(fb2)} = 1",
        conta,
        f"c = √{numero(c2)} = {texto_c}",
        f"Focos: {' e '.join(focos)}",
        f"Excentricidade: e = c / {'a' if no_x else 'b'} = {numero(c)} / {numero(maior)} = {numero(exc)}",
    ]
    valores = {"c": c, "excentricidade": exc, "focos_no_eixo": "x" if no_x else "y"}
    if curva == "hiperbole":
        m = fracao(b) / fracao(a)
        passos.append(f"Assíntotas: y = {soma([(m, 'x')])} e y = {soma([(-m, 'x')])}")
        valores["assintota"] = para_float(m)
    return Resposta(
        materia="matematica",
        titulo=nome,
        resultado=f"Focos: {' e '.join(focos)}; excentricidade = {numero(exc)}",
        formula=f"x² / a² {sinal} y² / b² = 1; " + ("c² = a² + b²" if curva == "hiperbole" else "c² = a² - b²" if no_x else "c² = b² - a², porque b > a"),
        dados={"a": numero(a), "b": numero(b)},
        passos=passos,
        explicacao=explicacao,
        valores=valores,
    )
