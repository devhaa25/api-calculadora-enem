"""Lei de Ohm, potência elétrica e associação de resistores."""

from math import sqrt
from typing import Literal

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Resposta
from app.comum.validacao import exigir_positivos

UNIDADES = {"U": "V", "R": "Ω", "i": "A", "P": "W"}


def resolver_ohm(
    tensao: float | None = None,
    resistencia: float | None = None,
    corrente: float | None = None,
    potencia: float | None = None,
) -> Resposta:
    informados = {"U": tensao, "R": resistencia, "i": corrente, "P": potencia}
    dados = {k: v for k, v in informados.items() if v is not None}
    if len(dados) != 2:
        raise ErroCalculo("Informe exatamente 2 dos 4 dados: tensao, resistencia, corrente e potencia.")
    exigir_positivos(tensao=tensao, resistencia=resistencia, corrente=corrente, potencia=potencia)

    g = dict(dados)
    passos: list[str] = []

    def achar(nome: str, valor: float, conta: str) -> None:
        g[nome] = valor
        passos.append(f"{nome} = {conta} = {numero(valor)} {UNIDADES[nome]}")

    if "i" not in g:
        if "P" not in g:
            achar("i", g["U"] / g["R"], f"U / R = {numero(g['U'])} / {numero(g['R'])}")
        elif "U" in g:
            achar("i", g["P"] / g["U"], f"P / U = {numero(g['P'])} / {numero(g['U'])}")
        else:
            achar("i", sqrt(g["P"] / g["R"]), f"√(P / R) = √({numero(g['P'])} / {numero(g['R'])})")
    if "U" not in g:
        if "R" in g:
            achar("U", g["R"] * g["i"], f"R·i = {numero(g['R'])}·{numero(g['i'])}")
        else:
            achar("U", g["P"] / g["i"], f"P / i = {numero(g['P'])} / {numero(g['i'])}")
    if "R" not in g:
        achar("R", g["U"] / g["i"], f"U / i = {numero(g['U'])} / {numero(g['i'])}")
    if "P" not in g:
        achar("P", g["U"] * g["i"], f"U·i = {numero(g['U'])}·{numero(g['i'])}")

    return Resposta(
        materia="fisica",
        titulo="Lei de Ohm e potência elétrica",
        resultado=" e ".join(f"{k} = {numero(g[k])} {UNIDADES[k]}" for k in UNIDADES if k not in dados),
        formula="U = R·i; P = U·i = R·i²",
        dados={k: f"{numero(v)} {UNIDADES[k]}" for k, v in dados.items()},
        passos=passos,
        explicacao="Em um resistor ôhmico, a corrente é proporcional à tensão. A potência é a energia elétrica transformada em calor a cada segundo.",
        valores=g,
    )


def resolver_resistores(
    resistores: list[float], associacao: Literal["serie", "paralelo"], tensao: float | None = None
) -> Resposta:
    if not resistores:
        raise ErroCalculo("Informe pelo menos um resistor.")
    exigir_positivos(tensao=tensao, **{f"R{i}": r for i, r in enumerate(resistores, 1)})

    serie = associacao == "serie"
    textos = [numero(r) for r in resistores]
    if serie:
        equivalente = sum(resistores)
        passos = ["Em série: Req = R₁ + R₂ + ...", f"Req = {' + '.join(textos)} = {numero(equivalente)} Ω"]
        explicacao = "Em série, a corrente é a mesma em todos os resistores e a tensão se divide entre eles."
    else:
        inverso = sum(1 / r for r in resistores)
        equivalente = 1 / inverso
        passos = [
            "Em paralelo: 1 / Req = 1 / R₁ + 1 / R₂ + ...",
            f"1 / Req = {' + '.join(f'1 / {t}' for t in textos)} = {numero(inverso)}",
            f"Req = 1 / {numero(inverso)} = {numero(equivalente)} Ω",
        ]
        explicacao = "Em paralelo, a tensão é a mesma em todos os resistores e a corrente se divide entre eles."

    dados = {f"R{i}": f"{t} Ω" for i, t in enumerate(textos, 1)}
    resultado = f"Req = {numero(equivalente)} Ω"
    valores: dict = {"equivalente": equivalente}
    if tensao is not None:
        dados["U"] = f"{numero(tensao)} V"
        total = tensao / equivalente
        passos.append(f"Corrente total: i = U / Req = {numero(tensao)} / {numero(equivalente)} = {numero(total)} A")
        resultado += f" e i = {numero(total)} A"
        por_resistor = []
        for i, r in enumerate(resistores, 1):
            u, corrente = (r * total, total) if serie else (tensao, tensao / r)
            por_resistor.append({"resistencia": r, "tensao": u, "corrente": corrente, "potencia": u * corrente})
            if serie:
                passos.append(f"U{i} = R{i}·i = {numero(r)}·{numero(total)} = {numero(u)} V")
            else:
                passos.append(f"i{i} = U / R{i} = {numero(tensao)} / {numero(r)} = {numero(corrente)} A")
        valores |= {"corrente_total": total, "potencia_total": tensao * total, "resistores": por_resistor}
    return Resposta(
        materia="fisica",
        titulo=f"Resistores em {'série' if serie else 'paralelo'}",
        resultado=resultado,
        formula="Req = R₁ + R₂ + ..." if serie else "1 / Req = 1 / R₁ + 1 / R₂ + ...",
        dados=dados,
        passos=passos,
        explicacao=explicacao,
        valores=valores,
    )
