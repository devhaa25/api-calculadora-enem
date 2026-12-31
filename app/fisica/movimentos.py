"""Lançamentos, movimento circular, colisões, encontro de móveis e centro de massa."""

from math import cos, hypot, pi, radians, sin, sqrt
from typing import Literal

from app.comum.formato import agrupado, numero, par
from app.comum.modelos import ErroCalculo, Lista, Numero, Resposta
from app.comum.validacao import exigir_positivos, sem_sujeira

n = numero


def resolver_lancamento(v0: Numero, angulo: Numero = 0, altura: Numero = 0, g: Numero = 10) -> Resposta:
    """Ângulo negativo lança para baixo; v₀ = 0 é a queda livre."""
    exigir_positivos(g=g)
    if v0 < 0:
        raise ErroCalculo("Informe a velocidade inicial sem sinal. Para lançar para baixo, use um ângulo negativo.")
    if not -90 <= angulo <= 90 or altura < 0:
        raise ErroCalculo("O ângulo deve ir de -90° a 90° e a altura inicial não pode ser negativa.")
    if altura == 0 and (v0 == 0 or angulo <= 0):
        tipo = "Na queda livre" if v0 == 0 else "No lançamento horizontal" if angulo == 0 else "No lançamento para baixo"
        raise ErroCalculo(f"{tipo}, informe uma altura inicial maior que zero.")
    vx, vy = v0 * round(cos(radians(angulo)), 12), v0 * sin(radians(angulo)) + 0.0
    sobe = vy > 0
    maxima = altura + vy**2 / (2 * g) if sobe else altura
    impacto = sqrt(vy**2 + 2 * g * altura)
    tempo = (vy + impacto) / g if sobe else 2 * altura / (impacto - vy)
    alcance = vx * tempo
    tipo = {0: "horizontal", 90: "vertical", -90: "vertical para baixo"}.get(angulo, "oblíquo" if sobe else "oblíquo para baixo")
    return Resposta(
        materia="fisica", titulo=f"Lançamento {tipo}" if v0 else "Queda livre",
        resultado=f"Altura máxima: {n(maxima)} m; Alcance: {n(alcance)} m; Tempo até o chão: {n(tempo)} s",
        formula=f"v₀ₓ = v₀·cos θ; v₀ᵧ = v₀·sen θ; {'H = h₀ + v₀ᵧ² / (2·g)' if sobe else 'H = h₀'}; A = v₀ₓ·t",
        dados={"v₀": f"{n(v0)} m/s", "θ": f"{n(angulo)}°", "h₀": f"{n(altura)} m", "g": f"{n(g)} m/s²"},
        passos=[
            f"Velocidade horizontal (constante): v₀ₓ = {n(v0)}·cos {_grau(angulo)} = {n(vx)} m/s",
            f"Velocidade vertical inicial: v₀ᵧ = {n(v0)}·sen {_grau(angulo)} = {n(vy)} m/s" + (", para baixo" if vy < 0 else ""),
            f"Altura máxima: H = {n(altura)} + {agrupado(vy)}² / (2·{n(g)}) = {n(maxima)} m" if sobe
            else f"Altura máxima: o corpo não sobe, então a maior altura é a inicial: H = h₀ = {n(maxima)} m",
            f"Velocidade vertical ao chegar ao solo: √(v₀ᵧ² + 2·g·h₀) = √({agrupado(vy)}² + 2·{n(g)}·{n(altura)}) = {n(impacto)} m/s, para baixo",
            f"Tempo total: t = ({n(vy)} + {n(impacto)}) / {agrupado(g)} = {n(tempo)} s",
            f"Alcance: A = {n(vx)}·{n(tempo)} = {n(alcance)} m",
        ],
        explicacao=(
            "Na queda livre, o corpo é solto do repouso e só a gravidade age sobre ele: a massa não interfere no tempo de queda. A resistência do ar é desprezada."
            if v0 == 0 else
            "O movimento é separado em dois: na horizontal, a velocidade é constante; na vertical, age a gravidade. A resistência do ar é desprezada."
        ),
        valores={"tempo": tempo, "alcance": alcance, "altura_maxima": maxima, "velocidade_final": hypot(vx, impacto)},
    )


def _grau(angulo: float) -> str:
    return f"({n(angulo)}°)" if angulo < 0 else f"{n(angulo)}°"


def resolver_circular(
    raio: Numero, periodo: Numero | None = None, frequencia: Numero | None = None, velocidade: Numero | None = None
) -> Resposta:
    informados = {"T": (periodo, "s"), "f": (frequencia, "Hz"), "v": (velocidade, "m/s")}
    dados = {k: f"{n(v)} {u}" for k, (v, u) in informados.items() if v is not None}
    if len(dados) != 1:
        raise ErroCalculo("Informe o raio e exatamente 1 destes dados: período, frequência ou velocidade.")
    exigir_positivos(raio=raio, periodo=periodo, frequencia=frequencia, velocidade=velocidade)
    passos = []
    if velocidade is not None:
        periodo = 2 * pi * raio / velocidade
        passos.append(f"T = 2·π·R / v = 2·π·{n(raio)} / {agrupado(velocidade)} = {n(periodo)} s")
    elif periodo is None:
        periodo = 1 / frequencia
        passos.append(f"T = 1 / f = 1 / {agrupado(frequencia)} = {n(periodo)} s")
    if frequencia is None:
        frequencia = 1 / periodo
        passos.append(f"f = 1 / T = 1 / {agrupado(periodo)} = {n(frequencia)} Hz")
    omega = 2 * pi / periodo
    v = omega * raio
    ac = v**2 / raio
    passos += [
        f"Velocidade angular: ω = 2·π / T = 2·π / {agrupado(periodo)} = {n(omega)} rad/s",
        f"Velocidade linear: v = ω·R = {n(omega)}·{n(raio)} = {n(v)} m/s",
        f"Aceleração centrípeta: a = v² / R = {agrupado(v)}² / {agrupado(raio)} = {n(ac)} m/s²",
    ]
    return Resposta(
        materia="fisica", titulo="Movimento circular uniforme",
        resultado=f"T = {n(periodo)} s; f = {n(frequencia)} Hz; ω = {n(omega)} rad/s; v = {n(v)} m/s; a = {n(ac)} m/s²",
        formula="f = 1 / T; ω = 2·π / T; v = ω·R; a = v² / R", dados={"R": f"{n(raio)} m", **dados}, passos=passos,
        explicacao="O valor da velocidade não muda, mas a direção sim. Por isso existe uma aceleração, chamada centrípeta, voltada para o centro.",
        valores={"periodo": periodo, "frequencia": frequencia, "omega": omega, "velocidade": v, "aceleracao": ac},
    )


def resolver_colisao(m1: Numero, v1: Numero, m2: Numero, v2: Numero = 0, restituicao: Numero = 1) -> Resposta:
    """O corpo 1 vem atrás do corpo 2; velocidades negativas apontam para trás."""
    exigir_positivos(m1=m1, m2=m2)
    if not 0 <= restituicao <= 1:
        raise ErroCalculo("O coeficiente de restituição vai de 0 (inelástica) a 1 (elástica).")
    if v1 <= v2:
        raise ErroCalculo("Para haver colisão, o corpo 1, que vem atrás, deve ter velocidade maior que a do corpo 2.")
    total, rel = m1 + m2, v1 - v2
    q = sem_sujeira(m1 * v1 + m2 * v2, m1 * v1, m2 * v2)
    f1, f2 = (sem_sujeira(q + troca, m1 * v1, m2 * v2, troca) / total + 0.0 for troca in (-m2 * restituicao * rel, m1 * restituicao * rel))
    antes, depois = (m1 * a**2 / 2 + m2 * b**2 / 2 for a, b in ((v1, v2), (f1, f2)))
    perdida = 0.0 if restituicao == 1 else antes - depois
    tipo = {0: "perfeitamente inelástica", 1: "perfeitamente elástica"}.get(restituicao, "parcialmente elástica")
    return Resposta(
        materia="fisica", titulo="Colisão unidimensional",
        resultado=f"v₁' = {n(f1)} m/s; v₂' = {n(f2)} m/s",
        formula="m₁·v₁ + m₂·v₂ = m₁·v₁' + m₂·v₂'; e = (v₂' - v₁') / (v₁ - v₂)",
        dados={"m₁": f"{n(m1)} kg", "v₁": f"{n(v1)} m/s", "m₂": f"{n(m2)} kg", "v₂": f"{n(v2)} m/s", "e": n(restituicao)},
        passos=[
            f"Quantidade de movimento antes: Q = {n(m1)}·{par(v1)} + {n(m2)}·{par(v2)} = {n(q)} kg·m/s",
            f"Velocidade de afastamento: v₂' - v₁' = e·(v₁ - v₂) = {n(restituicao)}·{n(rel)} = {n(restituicao * rel)} m/s",
            f"Da conservação, com v₂' = v₁' + {n(restituicao * rel)}: v₁' = (Q - m₂·e·(v₁ - v₂)) / (m₁ + m₂) = ({n(q)} - {n(m2)}·{n(restituicao * rel)}) / {n(total)} = {n(f1)} m/s",
            f"v₂' = v₁' + e·(v₁ - v₂) = {n(f1)} + {n(restituicao * rel)} = {n(f2)} m/s",
            f"Energia cinética: {n(antes)} J antes e {n(depois)} J depois; perda de {n(perdida)} J",
        ],
        explicacao=f"A colisão é {tipo}. A quantidade de movimento sempre se conserva; a energia cinética só se conserva na colisão perfeitamente elástica.",
        valores={"v1": f1, "v2": f2, "quantidade_de_movimento": q, "energia_perdida": perdida},
    )


def resolver_encontro(
    v1: Numero, s2: Numero, v2: Numero, s1: Numero = 0, unidades: Literal["m", "km"] = "m"
) -> Resposta:
    """Dois móveis em movimento uniforme na mesma reta; o sinal da velocidade dá o sentido."""
    distancia, tempo, rapidez = ("m", "s", "m/s") if unidades == "m" else ("km", "h", "km/h")
    if s1 == s2:
        raise ErroCalculo("Os móveis já estão na mesma posição. Informe posições iniciais diferentes.")
    if v1 == v2:
        if v1 == 0:
            raise ErroCalculo("Os dois móveis estão parados em posições diferentes, então nunca se encontram.")
        raise ErroCalculo("Com velocidades iguais e no mesmo sentido, a distância entre os móveis não muda e eles nunca se encontram.")
    t = (s2 - s1) / (v1 - v2)
    if t < 0:
        raise ErroCalculo("Com essas velocidades, os móveis se afastam e não se encontram. Confira os sinais.")
    posicao = sem_sujeira(s1 + v1 * t, s1, v1 * t)
    if v1 == 0 or v2 == 0:
        explicacao = "Um dos móveis está parado, então a velocidade relativa é a do outro."
    elif (v1 > 0) != (v2 > 0):
        explicacao = "Em sentidos opostos, a velocidade relativa é a soma dos módulos das velocidades."
    else:
        explicacao = "No mesmo sentido, a velocidade relativa é a diferença entre os módulos das velocidades."
    return Resposta(
        materia="fisica", titulo="Encontro de dois móveis", resultado=f"t = {n(t)} {tempo}; Posição do encontro: {n(posicao)} {distancia}",
        formula="S = S₀ + v·t; No encontro: S₁ = S₂",
        dados={
            "S₀₁": f"{n(s1)} {distancia}", "v₁": f"{n(v1)} {rapidez}",
            "S₀₂": f"{n(s2)} {distancia}", "v₂": f"{n(v2)} {rapidez}",
        },
        passos=[
            f"Móvel 1: S₁ = {n(s1)} + {par(v1)}·t",
            f"Móvel 2: S₂ = {n(s2)} + {par(v2)}·t",
            f"No encontro, S₁ = S₂: {n(s1)} + {par(v1)}·t = {n(s2)} + {par(v2)}·t",
            f"t = (S₀₂ - S₀₁) / (v₁ - v₂) = ({n(s2)} - {par(s1)}) / ({n(v1)} - {par(v2)}) = {n(t)} {tempo}",
            f"Posição do encontro: S = {n(s1)} + {par(v1)}·{n(t)} = {n(posicao)} {distancia}",
        ],
        explicacao=f"Os móveis se encontram quando ocupam a mesma posição no mesmo instante. {explicacao}",
        valores={"tempo": t, "posicao": posicao},
    )


def resolver_centro_de_massa(massas: Lista, xs: Lista, ys: Lista | None = None) -> Resposta:
    ys = ys or []
    if len(massas) != len(xs) or ys and len(ys) != len(massas):
        raise ErroCalculo("Cada massa precisa da sua posição, na mesma ordem.")
    if any(m < 1e-12 for m in massas):
        raise ErroCalculo("Todas as massas devem ser maiores que zero.")
    total = sum(massas)
    dados = {"massas": "; ".join(map(n, massas)), "posições x": "; ".join(map(n, xs))}
    passos = [f"Massa total: {' + '.join(map(n, massas))} = {n(total)}"]
    achados = {}
    for eixo, posicoes in (("x", xs), ("y", ys)):
        if posicoes:
            parcelas = [m * p for m, p in zip(massas, posicoes)]
            soma = sem_sujeira(sum(parcelas), *parcelas)
            achados[eixo] = soma / total
            passos.append(f"{eixo} = ({' + '.join(f'{n(m)}·{par(p)}' for m, p in zip(massas, posicoes))}) / {n(total)} = {n(soma)} / {n(total)} = {n(achados[eixo])}")
    if ys:
        dados["posições y"] = "; ".join(map(n, ys))
    return Resposta(
        materia="fisica", titulo="Centro de massa", resultado="; ".join(f"{k} do centro de massa = {n(v)}" for k, v in achados.items()),
        formula="x = (m₁·x₁ + m₂·x₂ + …) / (m₁ + m₂ + …)" + ("; y = (m₁·y₁ + m₂·y₂ + …) / (m₁ + m₂ + …)" if ys else ""), dados=dados, passos=passos,
        explicacao="É a média das posições, com as massas como pesos: fica mais perto do corpo mais pesado. O sistema se move como se toda a massa e as forças externas estivessem nesse ponto. O corpo apoiado só não tomba se a vertical desse ponto cair dentro da base.",
        valores=achados,
    )
