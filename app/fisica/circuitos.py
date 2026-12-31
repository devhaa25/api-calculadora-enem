"""Lei de Ohm, potência elétrica, associação de resistores, gerador real e capacitores."""

from math import sqrt
from typing import Literal

from app.comum.formato import agrupado, numero
from app.comum.modelos import ErroCalculo, Lista, Numero, Resposta
from app.comum.validacao import exigir_positivos

UNIDADES = {"U": "V", "R": "Ω", "i": "A", "P": "W"}


def _indice(i: int) -> str:
    return str(i).translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"))


def resolver_ohm(
    tensao: float | None = None,
    resistencia: float | None = None,
    corrente: float | None = None,
    potencia: float | None = None,
) -> Resposta:
    informados = {"U": tensao, "R": resistencia, "i": corrente, "P": potencia}
    dados = {k: v for k, v in informados.items() if v is not None}
    if len(dados) != 2:
        raise ErroCalculo("Informe exatamente 2 dos 4 dados: tensão, resistência, corrente e potência.")
    exigir_positivos(tensao=tensao, resistencia=resistencia, corrente=corrente, potencia=potencia)

    g = dict(dados)
    passos: list[str] = []

    def achar(nome: str, valor: float, conta: str) -> None:
        g[nome] = valor
        passos.append(f"{nome} = {conta} = {numero(valor)} {UNIDADES[nome]}")

    if "i" not in g:
        if "P" not in g:
            achar("i", g["U"] / g["R"], f"U / R = {numero(g['U'])} / {agrupado(g['R'])}")
        elif "U" in g:
            achar("i", g["P"] / g["U"], f"P / U = {numero(g['P'])} / {agrupado(g['U'])}")
        else:
            achar("i", sqrt(g["P"] / g["R"]), f"√(P / R) = √({numero(g['P'])} / {agrupado(g['R'])})")
    if "U" not in g:
        if "R" in g:
            achar("U", g["R"] * g["i"], f"R·i = {numero(g['R'])}·{numero(g['i'])}")
        else:
            achar("U", g["P"] / g["i"], f"P / i = {numero(g['P'])} / {agrupado(g['i'])}")
    if "R" not in g:
        achar("R", g["U"] / g["i"], f"U / i = {numero(g['U'])} / {agrupado(g['i'])}")
    if "P" not in g:
        achar("P", g["U"] * g["i"], f"U·i = {numero(g['U'])}·{numero(g['i'])}")

    return Resposta(
        materia="fisica",
        titulo="Lei de Ohm e potência elétrica",
        resultado="; ".join(f"{k} = {numero(g[k])} {UNIDADES[k]}" for k in UNIDADES if k not in dados),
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
            f"1 / Req = {' + '.join(f'1 / {agrupado(r)}' for r in resistores)} = {numero(inverso)}",
            f"Req = 1 / {agrupado(inverso)} = {numero(equivalente)} Ω",
        ]
        explicacao = "Em paralelo, a tensão é a mesma em todos os resistores e a corrente se divide entre eles."

    dados = {f"R{i}": f"{t} Ω" for i, t in enumerate(textos, 1)}
    resultado = f"Req = {numero(equivalente)} Ω"
    valores: dict = {"equivalente": equivalente}
    if tensao is not None:
        dados["U"] = f"{numero(tensao)} V"
        total = tensao / equivalente
        passos.append(f"Corrente total: i = U / Req = {numero(tensao)} / {agrupado(equivalente)} = {numero(total)} A")
        resultado += f"; i = {numero(total)} A"
        por_resistor = []
        for i, r in enumerate(resistores, 1):
            u, corrente = (r * total, total) if serie else (tensao, tensao / r)
            por_resistor.append({"resistencia": r, "tensao": u, "corrente": corrente, "potencia": u * corrente})
            if serie:
                passos.append(f"U{_indice(i)} = R{_indice(i)}·i = {numero(r)}·{numero(total)} = {numero(u)} V")
            else:
                passos.append(f"i{_indice(i)} = U / R{_indice(i)} = {numero(tensao)} / {agrupado(r)} = {numero(corrente)} A")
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


def resolver_gerador(
    fem: Numero, resistencia_interna: Numero, resistencia_externa: Numero | None = None,
    corrente: Numero | None = None, tensao: Numero | None = None,
) -> Resposta:
    if [resistencia_externa, corrente, tensao].count(None) != 2:
        raise ErroCalculo("Informe exatamente 1 destes dados: resistência do circuito, corrente ou tensão nos terminais.")
    exigir_positivos(
        fem=fem, resistencia_interna=resistencia_interna, resistencia_externa=resistencia_externa,
        corrente=corrente, tensao=tensao,
    )
    n, r = numero, resistencia_interna
    dados = {"E": f"{n(fem)} V", "r": f"{n(r)} Ω"}
    if resistencia_externa is not None:
        dados["R"] = f"{n(resistencia_externa)} Ω"
        corrente = fem / (resistencia_externa + r)
        tensao = resistencia_externa * corrente
        passos = [
            f"Corrente: i = E / (R + r) = {n(fem)} / ({n(resistencia_externa)} + {n(r)}) = {n(corrente)} A",
            f"Tensão nos terminais: U = E - r·i = {n(fem)} - {n(r)}·{n(corrente)} = {n(tensao)} V",
        ]
    elif corrente is not None:
        dados["i"] = f"{n(corrente)} A"
        tensao = fem - r * corrente
        if tensao <= 1e-12 * fem:
            raise ErroCalculo(f"A corrente deve ser menor que a de curto-circuito, E / r = {n(fem / r)} A.")
        resistencia_externa = tensao / corrente
        passos = [
            f"Tensão nos terminais: U = E - r·i = {n(fem)} - {n(r)}·{n(corrente)} = {n(tensao)} V",
            f"Resistência do circuito: R = U / i = {n(tensao)} / {agrupado(corrente)} = {n(resistencia_externa)} Ω",
        ]
    else:
        dados["U"] = f"{n(tensao)} V"
        if tensao >= fem:
            raise ErroCalculo("A tensão nos terminais deve ser menor que a força eletromotriz, pois parte dela se perde no gerador.")
        corrente = (fem - tensao) / r
        resistencia_externa = tensao / corrente
        passos = [
            f"U = E - r·i, então i = (E - U) / r = ({n(fem)} - {n(tensao)}) / {agrupado(r)} = {n(corrente)} A",
            f"Resistência do circuito: R = U / i = {n(tensao)} / {agrupado(corrente)} = {n(resistencia_externa)} Ω",
        ]
    total, util, dissipada, rendimento = fem * corrente, tensao * corrente, r * corrente**2, tensao / fem
    passos += [
        f"Potência total: Pt = E·i = {n(fem)}·{n(corrente)} = {n(total)} W",
        f"Potência útil: Pu = U·i = {n(tensao)}·{n(corrente)} = {n(util)} W",
        f"Potência dissipada no gerador: Pd = r·i² = {n(r)}·{agrupado(corrente)}² = {n(dissipada)} W",
        f"Rendimento: η = U / E = {n(tensao)} / {agrupado(fem)} = {n(rendimento * 100)}%",
    ]
    achados = {"i": f"{n(corrente)} A", "U": f"{n(tensao)} V", "R": f"{n(resistencia_externa)} Ω"}
    resultado = "; ".join(f"{nome} = {valor}" for nome, valor in achados.items() if nome not in dados)
    return Resposta(
        materia="fisica", titulo="Gerador elétrico real", resultado=f"{resultado}; η = {n(rendimento * 100)}%",
        formula="U = E - r·i; i = E / (R + r); η = U / E", dados=dados, passos=passos,
        explicacao=(
            "Uma pilha ou bateria real tem resistência interna, que transforma parte da energia em calor. "
            "Por isso a tensão nos terminais é menor que a força eletromotriz E e diminui quando a corrente aumenta."
        ),
        valores={
            "corrente": corrente, "tensao": tensao, "resistencia_externa": resistencia_externa, "potencia_total": total,
            "potencia_util": util, "potencia_dissipada": dissipada, "rendimento": rendimento,
        },
    )


def resolver_capacitor(capacitancia: Numero | None = None, tensao: Numero | None = None, carga: Numero | None = None) -> Resposta:
    """Capacitância em μF e carga em μC; a energia sai em joules."""
    n = numero
    informados = {"C": (capacitancia, "μF"), "U": (tensao, "V"), "Q": (carga, "μC")}
    dados = {nome: f"{n(v)} {unidade}" for nome, (v, unidade) in informados.items() if v is not None}
    if len(dados) != 2:
        raise ErroCalculo("Informe exatamente 2 dos 3 dados: capacitância, tensão e carga.")
    exigir_positivos(capacitancia=capacitancia, tensao=tensao, carga=carga)
    if carga is None:
        carga = capacitancia * tensao
        resultado, conta = f"Q = {n(carga)} μC", f"Q = {n(capacitancia)}·{n(tensao)}"
    elif tensao is None:
        tensao = carga / capacitancia
        resultado, conta = f"U = {n(tensao)} V", f"U = Q / C = {n(carga)} / {agrupado(capacitancia)}"
    else:
        capacitancia = carga / tensao
        resultado, conta = f"C = {n(capacitancia)} μF", f"C = Q / U = {n(carga)} / {agrupado(tensao)}"
    energia = carga * tensao / 2 * 1e-6
    return Resposta(
        materia="fisica", titulo="Capacitor", resultado=f"{resultado}; Energia armazenada: Ep = {n(energia)} J",
        formula="Q = C·U; Ep = Q·U / 2", dados=dados,
        passos=[
            "Q = C·U (com C em μF e U em V, a carga sai em μC)",
            f"{conta} = {resultado.split(' = ')[1]}",
            f"Energia em μJ: Ep = Q·U / 2 = {n(carga)}·{n(tensao)} / 2 = {n(carga * tensao / 2)} μJ",
            f"Em joules (1 μJ = 10^-6 J): Ep = {n(energia)} J",
        ],
        explicacao="O capacitor guarda cargas iguais e opostas em duas placas, e com elas energia elétrica. A capacitância diz quanta carga ele armazena para cada volt. O flash das câmeras e o desfibrilador usam essa energia.",
        valores={"capacitancia": capacitancia, "tensao": tensao, "carga": carga, "energia": energia},
    )


def resolver_capacitores(capacitancias: Lista, associacao: Literal["serie", "paralelo"], tensao: Numero | None = None) -> Resposta:
    if len(capacitancias) < 2 or any(c < 1e-12 for c in capacitancias):
        raise ErroCalculo("Informe ao menos duas capacitâncias, todas maiores que zero.")
    exigir_positivos(**{"tensão": tensao})
    lista = "; ".join(map(numero, capacitancias))
    if associacao == "paralelo":
        total = sum(capacitancias)
        formula = "Ceq = C₁ + C₂ + …"
        passos = [f"Em paralelo, somam-se: Ceq = {' + '.join(map(numero, capacitancias))} = {numero(total)} μF"]
        explicacao = "Em paralelo, todos têm a mesma tensão, e as cargas se somam. A capacitância equivalente é maior que a maior delas."
    else:
        inverso = sum(1 / c for c in capacitancias)
        total = 1 / inverso
        formula = "1 / Ceq = 1 / C₁ + 1 / C₂ + …"
        passos = [
            f"1 / Ceq = {' + '.join(f'1 / {agrupado(c)}' for c in capacitancias)} = {numero(inverso)}",
            f"Ceq = 1 / {agrupado(inverso)} = {numero(total)} μF",
        ]
        explicacao = "Em série, todos têm a mesma carga, e as tensões se somam. A capacitância equivalente é menor que a menor delas."
    resultado, dados, valores = f"Ceq = {numero(total)} μF", {"C": f"{lista} μF"}, {"equivalente": total}
    if tensao is not None:
        dados["U"] = f"{numero(tensao)} V"
        valores["carga"] = total * tensao
        passos.append(f"Carga total: Q = Ceq·U = {numero(total)}·{numero(tensao)} = {numero(total * tensao)} μC")
        resultado += f"; Q = {numero(total * tensao)} μC"
    return Resposta(
        materia="fisica", titulo=f"Capacitores em {'série' if associacao == 'serie' else 'paralelo'}", resultado=resultado, formula=formula,
        dados=dados, passos=passos, explicacao=f"{explicacao} A conta é a inversa da dos resistores: nos capacitores, somam-se os valores em paralelo e os inversos em série.", valores=valores,
    )
