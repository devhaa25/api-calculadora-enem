"""Concentração, diluição e pH."""

from math import log10

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Resposta
from app.comum.validacao import exigir_positivos
from app.quimica.formula import calcular_massa_molar, normalizar


def resolver_concentracao(
    soluto: str, massa: float | None = None, volume: float | None = None, molaridade: float | None = None
) -> Resposta:
    if [massa, volume, molaridade].count(None) != 1:
        raise ErroCalculo("Informe exatamente 2 dos 3 dados: massa, volume e molaridade.")
    exigir_positivos(massa=massa, volume=volume, molaridade=molaridade)
    molar = calcular_massa_molar(soluto)
    dados = {"soluto": normalizar(soluto)}
    if massa is not None:
        dados["m"] = f"{numero(massa)} g"
    if volume is not None:
        dados["V"] = f"{numero(volume)} L"
    if molaridade is not None:
        dados["ℳ"] = f"{numero(molaridade)} mol/L"

    passos = [f"Massa molar de {dados['soluto']}: M = {numero(molar)} g/mol"]
    if massa is None:
        n = molaridade * volume
        massa = n * molar
        passos += [
            f"n = ℳ·V = {numero(molaridade)}·{numero(volume)} = {numero(n)} mol",
            f"m = n·M = {numero(n)}·{numero(molar)} = {numero(massa)} g",
        ]
        resultado = f"m = {numero(massa)} g"
    else:
        n = massa / molar
        passos.append(f"n = m / M = {numero(massa)} / {numero(molar)} = {numero(n)} mol")
        if volume is None:
            volume = n / molaridade
            passos.append(f"V = n / ℳ = {numero(n)} / {numero(molaridade)} = {numero(volume)} L")
            resultado = f"V = {numero(volume)} L"
        else:
            molaridade = n / volume
            passos.append(f"ℳ = n / V = {numero(n)} / {numero(volume)} = {numero(molaridade)} mol/L")
            resultado = f"ℳ = {numero(molaridade)} mol/L"
    comum = massa / volume
    passos.append(f"Concentração comum: C = m / V = {numero(massa)} / {numero(volume)} = {numero(comum)} g/L")
    return Resposta(
        materia="quimica",
        titulo="Concentração de soluções",
        resultado=f"{resultado}; C = {numero(comum)} g/L",
        formula="ℳ = n / V; C = m / V; n = m / M",
        dados=dados,
        passos=passos,
        explicacao="V é o volume da solução em litros (1 L = 1000 mL). A molaridade (ℳ) conta os mols de soluto por litro, e a concentração comum (C), os gramas.",
        valores={"massa": massa, "volume": volume, "molaridade": molaridade, "mol": n, "concentracao_comum": comum},
    )


def resolver_diluicao(
    c1: float | None = None, v1: float | None = None, c2: float | None = None, v2: float | None = None
) -> Resposta:
    g = {"C₁": c1, "V₁": v1, "C₂": c2, "V₂": v2}
    dados = {k: v for k, v in g.items() if v is not None}
    if len(dados) != 3:
        raise ErroCalculo("Informe exatamente 3 dos 4 dados: C₁, V₁, C₂ e V₂.")
    exigir_positivos(c1=c1, v1=v1, c2=c2, v2=v2)
    falta = next(k for k, v in g.items() if v is None)
    # O par conhecido dá o produto C·V; o que falta é esse produto dividido pelo seu parceiro.
    parceiro = {"C₁": "V₁", "V₁": "C₁", "C₂": "V₂", "V₂": "C₂"}[falta]
    x, y = (k for k in g if k not in (falta, parceiro))
    g[falta] = g[x] * g[y] / g[parceiro]
    if g["V₂"] < g["V₁"] * (1 - 1e-9):
        raise ErroCalculo("Na diluição, o volume final não pode ser menor que o inicial. Confira os dados.")
    agua = max(0.0, g["V₂"] - g["V₁"])
    return Resposta(
        materia="quimica",
        titulo="Diluição",
        resultado=f"{falta} = {numero(g[falta])}; Solvente adicionado = {numero(agua)}",
        formula="C₁·V₁ = C₂·V₂",
        dados={k: numero(v) for k, v in dados.items()},
        passos=[
            f"C₁·V₁ = C₂·V₂, então {falta} = {x}·{y} / {parceiro}",
            f"{falta} = {numero(g[x])}·{numero(g[y])} / {numero(g[parceiro])} = {numero(g[falta])}",
            f"Solvente adicionado: V₂ - V₁ = {numero(g['V₂'])} - {numero(g['V₁'])} = {numero(agua)}",
        ],
        explicacao=(
            "Ao diluir, só se acrescenta solvente: a quantidade de soluto não muda. "
            "Use a mesma unidade nos dois volumes e a mesma nas duas concentrações; o resultado sai nessas unidades."
        ),
        valores={"c1": g["C₁"], "v1": g["V₁"], "c2": g["C₂"], "v2": g["V₂"], "solvente": agua},
    )


def resolver_ph(
    ph: float | None = None, poh: float | None = None, h: float | None = None, oh: float | None = None
) -> Resposta:
    informados = {"pH": ph, "pOH": poh, "[H⁺]": h, "[OH⁻]": oh}
    dados = {k: v for k, v in informados.items() if v is not None}
    if len(dados) != 1:
        raise ErroCalculo("Informe exatamente 1 dado: pH, pOH, [H⁺] ou [OH⁻].")
    nome, valor = next(iter(dados.items()))
    if nome.startswith("[") and valor <= 0:
        raise ErroCalculo("A concentração deve ser maior que zero.")

    passos = []
    if nome.startswith("["):
        p = -log10(valor) + 0.0
        sigla = "pH" if nome == "[H⁺]" else "pOH"
        passos.append(f"{sigla} = -log {nome} = -log({numero(valor)}) = {numero(p)}")
    else:
        p, sigla = valor, nome
    if not -1e-9 <= p <= 14 + 1e-9:
        raise ErroCalculo("O valor fica fora da escala usual de pH, de 0 a 14.")
    outra = "pOH" if sigla == "pH" else "pH"
    passos.append(f"pH + pOH = 14, então {outra} = 14 - {numero(p)} = {numero(14 - p)}")
    ph, poh = (p, 14 - p) if sigla == "pH" else (14 - p, p)
    concentracoes = {"[H⁺]": (10**-ph, "pH", ph), "[OH⁻]": (10**-poh, "pOH", poh)}
    for ion, (c, s, expoente) in concentracoes.items():
        if ion != nome:
            passos.append(f"{ion} = 10^(-{s}) = 10^(-{numero(expoente)}) = {numero(c)} mol/L")
    meio = "neutro" if abs(ph - 7) < 1e-9 else "ácido" if ph < 7 else "básico"
    return Resposta(
        materia="quimica",
        titulo="pH e pOH",
        resultado=f"pH = {numero(ph)}; pOH = {numero(poh)}; Meio {meio}",
        formula="pH = -log [H⁺]; pOH = -log [OH⁻]; pH + pOH = 14",
        dados={nome: numero(valor) + (" mol/L" if nome.startswith("[") else "")},
        passos=passos,
        explicacao=(
            "A 25 °C, pH menor que 7 indica meio ácido, igual a 7, neutro, e maior que 7, básico. Cada unidade de pH corresponde a uma concentração de H⁺ 10 vezes maior ou menor. "
            "[H⁺] é a concentração total na solução. Um ácido muito diluído, como 10^-8 mol/L, não a deixa básica: a própria água também fornece H⁺."
        ),
        valores={"ph": ph, "poh": poh, "h": concentracoes["[H⁺]"][0], "oh": concentracoes["[OH⁻]"][0], "meio": meio},
    )
