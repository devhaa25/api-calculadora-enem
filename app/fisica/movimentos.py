"""Lançamentos, movimento circular e colisões."""

from math import cos, hypot, pi, radians, sin, sqrt

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.comum.validacao import exigir_positivos

n = numero


def resolver_lancamento(v0: Numero, angulo: Numero = 0, altura: Numero = 0, g: Numero = 10) -> Resposta:
    exigir_positivos(v0=v0, g=g)
    if not 0 <= angulo <= 90 or altura < 0:
        raise ErroCalculo("O ângulo deve ir de 0° a 90° e a altura inicial não pode ser negativa.")
    if angulo == 0 and altura == 0:
        raise ErroCalculo("No lançamento horizontal, informe uma altura inicial maior que zero.")
    vx, vy = v0 * round(cos(radians(angulo)), 12), v0 * sin(radians(angulo))
    maxima = altura + vy**2 / (2 * g)
    impacto = sqrt(vy**2 + 2 * g * altura)
    tempo = (vy + impacto) / g
    alcance = vx * tempo
    tipo = {0: "horizontal", 90: "vertical"}.get(angulo, "oblíquo")
    return Resposta(
        materia="fisica", titulo=f"Lançamento {tipo}",
        resultado=f"tempo = {n(tempo)} s; alcance = {n(alcance)} m; altura máxima = {n(maxima)} m",
        formula="v₀ₓ = v₀·cos θ; v₀ᵧ = v₀·sen θ; H = h₀ + v₀ᵧ² / (2·g); A = v₀ₓ·t",
        dados={"v₀": f"{n(v0)} m/s", "θ": f"{n(angulo)}°", "h₀": f"{n(altura)} m", "g": f"{n(g)} m/s²"},
        passos=[
            f"Velocidade horizontal (constante): v₀ₓ = {n(v0)}·cos {n(angulo)}° = {n(vx)} m/s",
            f"Velocidade vertical inicial: v₀ᵧ = {n(v0)}·sen {n(angulo)}° = {n(vy)} m/s",
            f"Altura máxima: H = {n(altura)} + {n(vy)}² / (2·{n(g)}) = {n(maxima)} m",
            f"Velocidade vertical ao chegar ao solo: √(v₀ᵧ² + 2·g·h₀) = {n(impacto)} m/s, para baixo",
            f"Tempo total: t = ({n(vy)} + {n(impacto)}) / {n(g)} = {n(tempo)} s",
            f"Alcance: A = {n(vx)}·{n(tempo)} = {n(alcance)} m",
        ],
        explicacao="O movimento é separado em dois: na horizontal, a velocidade é constante; na vertical, age a gravidade. A resistência do ar é desprezada.",
        valores={"tempo": tempo, "alcance": alcance, "altura_maxima": maxima, "velocidade_final": hypot(vx, impacto)},
    )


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
        passos.append(f"T = 2·π·R / v = 2·π·{n(raio)} / {n(velocidade)} = {n(periodo)} s")
    elif periodo is None:
        periodo = 1 / frequencia
        passos.append(f"T = 1 / f = 1 / {n(frequencia)} = {n(periodo)} s")
    if frequencia is None:
        frequencia = 1 / periodo
        passos.append(f"f = 1 / T = 1 / {n(periodo)} = {n(frequencia)} Hz")
    omega = 2 * pi / periodo
    v = omega * raio
    ac = v**2 / raio
    passos += [
        f"Velocidade angular: ω = 2·π / T = {n(omega)} rad/s",
        f"Velocidade linear: v = ω·R = {n(omega)}·{n(raio)} = {n(v)} m/s",
        f"Aceleração centrípeta: a = v² / R = {n(v)}² / {n(raio)} = {n(ac)} m/s²",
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
    total, q, rel = m1 + m2, m1 * v1 + m2 * v2, v1 - v2
    f1 = (q - m2 * restituicao * rel) / total + 0.0
    f2 = (q + m1 * restituicao * rel) / total + 0.0
    antes, depois = (m1 * a**2 / 2 + m2 * b**2 / 2 for a, b in ((v1, v2), (f1, f2)))
    perdida = 0.0 if restituicao == 1 else antes - depois
    tipo = {0: "perfeitamente inelástica", 1: "perfeitamente elástica"}.get(restituicao, "parcialmente elástica")
    return Resposta(
        materia="fisica", titulo="Colisão unidimensional",
        resultado=f"v₁' = {n(f1)} m/s e v₂' = {n(f2)} m/s",
        formula="m₁·v₁ + m₂·v₂ = m₁·v₁' + m₂·v₂'; e = (v₂' - v₁') / (v₁ - v₂)",
        dados={"m₁": f"{n(m1)} kg", "v₁": f"{n(v1)} m/s", "m₂": f"{n(m2)} kg", "v₂": f"{n(v2)} m/s", "e": n(restituicao)},
        passos=[
            f"Quantidade de movimento antes: Q = {n(m1)}·{par(v1)} + {n(m2)}·{par(v2)} = {n(q)} kg·m/s",
            f"Velocidade de afastamento: v₂' - v₁' = e·(v₁ - v₂) = {n(restituicao)}·{n(rel)} = {n(restituicao * rel)} m/s",
            f"Resolvendo o sistema: v₁' = {n(f1)} m/s e v₂' = {n(f2)} m/s",
            f"Energia cinética: {n(antes)} J antes e {n(depois)} J depois; perda de {n(perdida)} J",
        ],
        explicacao=f"A colisão é {tipo}. A quantidade de movimento sempre se conserva; a energia cinética só se conserva na colisão perfeitamente elástica.",
        valores={"v1": f1, "v2": f2, "quantidade_de_movimento": q, "energia_perdida": perdida},
    )
