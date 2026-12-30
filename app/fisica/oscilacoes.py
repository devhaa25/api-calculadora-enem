"""Pêndulo simples, sistema massa-mola e nível sonoro."""

from math import log10, pi, sqrt
from typing import Literal

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.comum.validacao import exigir_positivos

n = numero
LIMIAR = 1e-12  # menor intensidade audível, em W/m²


def resolver_mhs(
    sistema: Literal["pendulo", "mola"], comprimento: Numero | None = None, g: Numero = 10,
    massa: Numero | None = None, constante: Numero | None = None, periodo: Numero | None = None,
) -> Resposta:
    if sistema == "pendulo":
        return _pendulo(comprimento, g, periodo)
    return _massa_mola(massa, constante, periodo)


def _resposta(titulo: str, formula: str, dados: dict, passos: list[str], resultado: str, explicacao: str, valores: dict) -> Resposta:
    frequencia = 1 / valores["periodo"]
    passos.append(f"Frequência: f = 1 / T = 1 / {n(valores['periodo'])} = {n(frequencia)} Hz")
    return Resposta(
        materia="fisica", titulo=titulo, resultado=f"{resultado}; f = {n(frequencia)} Hz", formula=formula,
        dados=dados, passos=passos, explicacao=explicacao, valores={**valores, "frequencia": frequencia},
    )


def _pendulo(comprimento: float | None, g: float, periodo: float | None) -> Resposta:
    if (comprimento is None) == (periodo is None):
        raise ErroCalculo("No pêndulo, informe o comprimento do fio ou o período, e deixe o outro em branco.")
    exigir_positivos(comprimento=comprimento, g=g, periodo=periodo)
    formula, gravidade = "T = 2·π·√(L / g)", {"g": f"{n(g)} m/s²"}
    if periodo is None:
        periodo = 2 * pi * sqrt(comprimento / g)
        dados = {"L": f"{n(comprimento)} m", **gravidade}
        resultado = f"T = {n(periodo)} s"
        passos = [formula, f"T = 2·π·√({n(comprimento)} / {n(g)}) = {n(periodo)} s"]
    else:
        comprimento = g * periodo**2 / (4 * pi**2)
        dados = {"T": f"{n(periodo)} s", **gravidade}
        resultado = f"L = {n(comprimento)} m"
        passos = [
            formula,
            "Elevando os dois lados ao quadrado: T² = 4·π²·L / g",
            f"L = g·T² / (4·π²) = {n(g)}·{n(periodo)}² / (4·π²) = {n(comprimento)} m",
        ]
    return _resposta(
        "Pêndulo simples", formula, dados, passos, resultado,
        "O período do pêndulo depende só do comprimento do fio e da gravidade: a massa não interfere. A fórmula vale para oscilações pequenas, de até cerca de 10°.",
        {"periodo": periodo, "comprimento": comprimento},
    )


def _massa_mola(massa: float | None, constante: float | None, periodo: float | None) -> Resposta:
    informados = {"m": (massa, "kg"), "k": (constante, "N/m"), "T": (periodo, "s")}
    dados = {nome: f"{n(v)} {unidade}" for nome, (v, unidade) in informados.items() if v is not None}
    if len(dados) != 2:
        raise ErroCalculo("No sistema massa-mola, informe exatamente 2 destes dados: massa, constante da mola e período.")
    exigir_positivos(massa=massa, constante=constante, periodo=periodo)
    formula = "T = 2·π·√(m / k)"
    quadrado = "Elevando os dois lados ao quadrado: T² = 4·π²·m / k"
    if periodo is None:
        periodo = 2 * pi * sqrt(massa / constante)
        resultado = f"T = {n(periodo)} s"
        passos = [formula, f"T = 2·π·√({n(massa)} / {n(constante)}) = {n(periodo)} s"]
    elif massa is None:
        massa = constante * periodo**2 / (4 * pi**2)
        resultado = f"m = {n(massa)} kg"
        passos = [formula, quadrado, f"m = k·T² / (4·π²) = {n(constante)}·{n(periodo)}² / (4·π²) = {n(massa)} kg"]
    else:
        constante = 4 * pi**2 * massa / periodo**2
        resultado = f"k = {n(constante)} N/m"
        passos = [formula, quadrado, f"k = 4·π²·m / T² = 4·π²·{n(massa)} / {n(periodo)}² = {n(constante)} N/m"]
    return _resposta(
        "Sistema massa-mola", formula, dados, passos, resultado,
        "Quanto maior a massa, mais lenta é a oscilação; quanto mais rígida a mola, mais rápida. A amplitude e a gravidade não alteram o período. O atrito é desprezado.",
        {"periodo": periodo, "massa": massa, "constante": constante},
    )


def resolver_nivel_sonoro(intensidade: Numero | None = None, nivel: Numero | None = None) -> Resposta:
    if (intensidade is None) == (nivel is None):
        raise ErroCalculo("Informe a intensidade ou o nível sonoro, e deixe o outro em branco.")
    formula = "β = 10·log (I / I₀), com I₀ = 10^-12 W/m²"
    if nivel is None:
        if not LIMIAR <= intensidade <= 1e8:
            raise ErroCalculo("A intensidade deve ir de 10^-12 W/m², o som mais fraco que se ouve, até 10^8 W/m².")
        dados = {"I": f"{n(intensidade)} W/m²"}
        nivel = 10 * log10(intensidade / LIMIAR) + 0.0
        resultado = f"β = {n(nivel)} dB"
        passos = [
            formula,
            f"I / I₀ = {n(intensidade)} / 10^-12 = {n(intensidade / LIMIAR)}",
            f"β = 10·log ({n(intensidade / LIMIAR)}) = 10·{n(nivel / 10)} = {n(nivel)} dB",
        ]
    else:
        if not 0 <= nivel <= 200:
            raise ErroCalculo("O nível sonoro deve ir de 0 dB, o som mais fraco que se ouve, até 200 dB.")
        dados = {"β": f"{n(nivel)} dB"}
        intensidade = 10 ** (nivel / 10 - 12)
        resultado = f"I = {n(intensidade)} W/m²"
        passos = [
            formula,
            f"log (I / I₀) = β / 10 = {n(nivel)} / 10 = {n(nivel / 10)}",
            f"Pela definição de logaritmo: I / I₀ = 10^({n(nivel / 10)})",
            f"I = 10^-12·10^({n(nivel / 10)}) = {n(intensidade)} W/m²",
        ]
    return Resposta(
        materia="fisica", titulo="Nível sonoro", resultado=resultado, formula=formula, dados=dados, passos=passos,
        explicacao="A escala é logarítmica: a cada 10 dB a mais, a intensidade fica 10 vezes maior. Uma conversa tem cerca de 60 dB, e a exposição prolongada acima de 85 dB pode prejudicar a audição.",
        valores={"intensidade": intensidade, "nivel": nivel},
    )
