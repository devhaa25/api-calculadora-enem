"""Movimento uniformemente variado: com 3 grandezas, encontra as outras 2."""

from math import sqrt

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Resposta
from app.comum.validacao import sem_sujeira

NOMES = {"v0": "v₀", "v": "v", "a": "a", "t": "t", "d": "ΔS"}
UNIDADES = {"v0": "m/s", "v": "m/s", "a": "m/s²", "t": "s", "d": "m"}


def _com_unidade(nome: str, valor: float) -> str:
    return f"{numero(valor)} {UNIDADES[nome]}"


def _deslocamento(v0: float, a: float, t: float, passos: list[str]) -> float:
    d = sem_sujeira(v0 * t + a * t**2 / 2, v0 * t, a * t**2 / 2)
    passos += [
        "ΔS = v₀·t + a·t² / 2",
        f"ΔS = {par(v0)}·{par(t)} + {par(a)}·{par(t)}² / 2 = {numero(d)} m",
    ]
    return d


def _torricelli(g: dict[str, float], falta: str, passos: list[str]) -> list[dict[str, float]]:
    """Conhecidos a, ΔS e uma das velocidades. Pode haver duas soluções."""
    a, d = g["a"], g["d"]
    conhecida = "v" if falta == "v0" else "v0"
    vel = g[conhecida]

    if a == 0:
        if vel == 0:
            raise ErroCalculo("Com velocidade e aceleração iguais a zero, o corpo está parado: não dá para achar o tempo.")
        t = d / vel
        if t < 0:
            raise ErroCalculo("Esses dados levam a um tempo negativo. Confira os sinais.")
        passos += [
            "Como a = 0, a velocidade é constante: v = v₀",
            f"t = ΔS / v = {numero(d)} / {par(vel)} = {numero(t)} s",
        ]
        return [{**g, falta: vel, "t": t}]

    sinal = 1 if falta == "v" else -1
    termo = 2 * a * d
    quadrado = vel**2 + sinal * termo
    quadrado = sem_sujeira(quadrado, vel**2, termo)
    op = "+" if sinal == 1 else "-"
    passos += [
        "Equação de Torricelli: v² = v₀² + 2·a·ΔS",
        f"{NOMES[falta]}² = {par(vel)}² {op} 2·{par(a)}·{par(d)} = {numero(quadrado)}",
    ]
    if quadrado < 0:
        raise ErroCalculo("Situação impossível: o quadrado da velocidade seria negativo. O corpo não chega a essa posição.")

    raiz = sqrt(quadrado)
    if raiz:
        passos.append(f"{NOMES[falta]} = ±√{numero(quadrado)}: são duas raízes, {numero(raiz)} e {numero(-raiz)}, e só valem as de tempo positivo")
    solucoes = []
    for candidata in [raiz, -raiz] if raiz else [0.0]:
        completo = {**g, falta: candidata}
        completo["t"] = sem_sujeira(completo["v"] - completo["v0"], completo["v"], completo["v0"]) / a
        if completo["t"] >= 0:
            solucoes.append(completo)
    # Sem deslocamento, t = 0 é só o instante inicial; prefere-se a volta ao ponto.
    solucoes = [s for s in solucoes if s["t"] > 0] or solucoes
    if not solucoes:
        raise ErroCalculo("Esses dados levam a um tempo negativo. Confira os sinais.")
    solucoes.sort(key=lambda s: s["t"])
    for s in solucoes:
        passos += [
            f"{NOMES[falta]} = {numero(s[falta])} m/s",
            f"t = (v - v₀) / a = ({numero(s['v'])} - {par(s['v0'])}) / {par(a)} = {numero(s['t'])} s",
        ]
    return solucoes


def _resolver_grandezas(g: dict[str, float], passos: list[str]) -> list[dict[str, float]]:
    tem = set(g)
    if tem == {"v0", "a", "d"}:
        return _torricelli(g, "v", passos)
    if tem == {"v", "a", "d"}:
        return _torricelli(g, "v0", passos)

    g = dict(g)
    if "t" in g and g["t"] == 0 and "a" not in g:
        raise ErroCalculo("Com tempo igual a zero não é possível calcular a aceleração.")

    if tem == {"v0", "v", "d"}:
        soma = g["v0"] + g["v"]
        if soma == 0 or g["d"] == 0:
            raise ErroCalculo("Com esses dados não é possível determinar o tempo. Informe a aceleração ou o tempo.")
        g["t"] = 2 * g["d"] / soma
        passos += [
            "ΔS = (v₀ + v)·t / 2, então t = 2·ΔS / (v₀ + v)",
            f"t = 2·{par(g['d'])} / ({numero(g['v0'])} + {par(g['v'])}) = {numero(g['t'])} s",
        ]
    elif tem == {"v0", "v", "a"}:
        if g["a"] == 0:
            raise ErroCalculo("Com aceleração zero, a velocidade não muda: informe o tempo ou o deslocamento.")
        g["t"] = sem_sujeira(g["v"] - g["v0"], g["v"], g["v0"]) / g["a"]
        passos += [
            "v = v₀ + a·t, então t = (v - v₀) / a",
            f"t = ({numero(g['v'])} - {par(g['v0'])}) / {par(g['a'])} = {numero(g['t'])} s",
        ]
    elif tem == {"a", "t", "d"}:
        if g["t"] == 0:
            raise ErroCalculo("Com tempo igual a zero não é possível calcular a velocidade.")
        g["v0"] = sem_sujeira(g["d"] / g["t"] - g["a"] * g["t"] / 2, g["d"] / g["t"], g["a"] * g["t"] / 2)
        passos += [
            "ΔS = v₀·t + a·t² / 2, então v₀ = ΔS / t - a·t / 2",
            f"v₀ = {numero(g['d'])} / {par(g['t'])} - {par(g['a'])}·{par(g['t'])} / 2 = {numero(g['v0'])} m/s",
        ]
    elif tem == {"v0", "t", "d"} or tem == {"v", "t", "d"}:
        falta, tenho = ("v", "v0") if "v0" in g else ("v0", "v")
        g[falta] = sem_sujeira(2 * g["d"] / g["t"] - g[tenho], 2 * g["d"] / g["t"], g[tenho])
        passos += [
            f"ΔS = (v₀ + v)·t / 2, então {NOMES[falta]} = 2·ΔS / t - {NOMES[tenho]}",
            f"{NOMES[falta]} = 2·{par(g['d'])} / {par(g['t'])} - {par(g[tenho])} = {numero(g[falta])} m/s",
        ]

    if g.get("t", 0) < 0:
        raise ErroCalculo("Esses dados levam a um tempo negativo. Confira os sinais.")

    if "a" not in g:
        g["a"] = sem_sujeira(g["v"] - g["v0"], g["v"], g["v0"]) / g["t"]
        passos += [
            "a = (v - v₀) / t",
            f"a = ({numero(g['v'])} - {par(g['v0'])}) / {par(g['t'])} = {numero(g['a'])} m/s²",
        ]
    if "v" not in g:
        g["v"] = sem_sujeira(g["v0"] + g["a"] * g["t"], g["v0"], g["a"] * g["t"])
        passos += [
            "v = v₀ + a·t",
            f"v = {numero(g['v0'])} + {par(g['a'])}·{par(g['t'])} = {numero(g['v'])} m/s",
        ]
    if "v0" not in g:
        g["v0"] = sem_sujeira(g["v"] - g["a"] * g["t"], g["v"], g["a"] * g["t"])
        passos += [
            "v = v₀ + a·t, então v₀ = v - a·t",
            f"v₀ = {numero(g['v'])} - {par(g['a'])}·{par(g['t'])} = {numero(g['v0'])} m/s",
        ]
    if "d" not in g:
        g["d"] = _deslocamento(g["v0"], g["a"], g["t"], passos)
    return [g]


def resolver(
    v0: float | None = None,
    v: float | None = None,
    a: float | None = None,
    t: float | None = None,
    d: float | None = None,
    velocidade_em_kmh: bool = False,
) -> Resposta:
    informadas = {"v0": v0, "v": v, "a": a, "t": t, "d": d}
    grandezas = {nome: valor for nome, valor in informadas.items() if valor is not None}
    if len(grandezas) != 3:
        raise ErroCalculo("Informe exatamente 3 das 5 grandezas: v₀, v, a, t e ΔS.")
    if grandezas.get("t", 0) < 0:
        raise ErroCalculo("O tempo não pode ser negativo.")

    passos: list[str] = []
    dados = {}
    for nome, valor in grandezas.items():
        if velocidade_em_kmh and nome in ("v0", "v"):
            dados[NOMES[nome]] = f"{numero(valor)} km/h"
            grandezas[nome] = valor / 3.6
            passos.append(f"{NOMES[nome]} = {numero(valor)} km/h ÷ 3,6 = {numero(valor / 3.6)} m/s")
        else:
            dados[NOMES[nome]] = _com_unidade(nome, valor)

    solucoes = _resolver_grandezas(grandezas, passos)
    faltavam = [nome for nome in NOMES if nome not in grandezas]
    achados = [[f"{NOMES[n]} = {_com_unidade(n, s[n])}" for n in faltavam] for s in solucoes]
    # Uma informação por linha: cada solução na sua ou, se for uma só, cada grandeza.
    resultado = "; ".join(achados[0]) if len(achados) == 1 else "; ".join(
        f"{i}ª solução: {' e '.join(textos)}" for i, textos in enumerate(achados, 1)
    )

    explicacao = "No MUV a aceleração é constante, ou seja, a velocidade varia sempre a mesma quantidade a cada segundo."
    if len(solucoes) > 1:
        explicacao += " Há duas respostas possíveis para os dados informados; use o enunciado para escolher."

    return Resposta(
        materia="fisica",
        titulo="Movimento uniformemente variado (MUV)",
        resultado=resultado,
        formula="v = v₀ + a·t; ΔS = v₀·t + a·t² / 2; v² = v₀² + 2·a·ΔS",
        dados=dados,
        passos=passos,
        explicacao=explicacao,
        valores={"solucoes": solucoes},
    )
