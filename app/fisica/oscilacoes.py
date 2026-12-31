"""Pêndulo simples, massa-mola, nível sonoro, efeito Doppler, cordas, tubos e fótons."""

from math import isclose, log10, pi, sqrt
from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import agrupado, numero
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
    passos.append(f"Frequência: f = 1 / T = 1 / {agrupado(valores['periodo'])} = {n(frequencia)} Hz")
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
        passos = [formula, f"T = 2·π·√({n(comprimento)} / {agrupado(g)}) = {n(periodo)} s"]
    else:
        comprimento = g * periodo**2 / (4 * pi**2)
        dados = {"T": f"{n(periodo)} s", **gravidade}
        resultado = f"L = {n(comprimento)} m"
        passos = [
            formula,
            "Elevando os dois lados ao quadrado: T² = 4·π²·L / g",
            f"L = g·T² / (4·π²) = {n(g)}·{agrupado(periodo)}² / (4·π²) = {n(comprimento)} m",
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
        passos = [formula, f"T = 2·π·√({n(massa)} / {agrupado(constante)}) = {n(periodo)} s"]
    elif massa is None:
        massa = constante * periodo**2 / (4 * pi**2)
        resultado = f"m = {n(massa)} kg"
        passos = [formula, quadrado, f"m = k·T² / (4·π²) = {n(constante)}·{agrupado(periodo)}² / (4·π²) = {n(massa)} kg"]
    else:
        constante = 4 * pi**2 * massa / periodo**2
        resultado = f"k = {n(constante)} N/m"
        passos = [formula, quadrado, f"k = 4·π²·m / T² = 4·π²·{n(massa)} / {agrupado(periodo)}² = {n(constante)} N/m"]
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


def resolver_doppler(
    frequencia: Numero, fonte: Numero = 0, observador: Numero = 0, movimento: Literal["aproximacao", "afastamento", "fonte_atras", "ouvinte_atras"] = "aproximacao",
    som: Numero = 340,
) -> Resposta:
    """Velocidades em módulo. Em "fonte_atras" e "ouvinte_atras", os dois vão no mesmo sentido, um atrás do outro."""
    exigir_positivos(**{"frequência": frequencia, "velocidade do som": som})
    if fonte < 0 or observador < 0:
        raise ErroCalculo("Informe as velocidades sem sinal e escolha como os dois se movem.")
    if fonte >= som or observador >= som:
        raise ErroCalculo("As velocidades devem ser menores que a do som.")
    # Cada um tem o seu sinal: ir em direção ao outro sempre deixa o som mais agudo.
    ouvinte_vai = movimento in ("aproximacao", "ouvinte_atras")
    fonte_vai = movimento in ("aproximacao", "fonte_atras")
    s_cima, s_baixo = "+" if ouvinte_vai else "-", "-" if fonte_vai else "+"
    cima = som + (observador if ouvinte_vai else -observador)
    baixo = som - (fonte if fonte_vai else -fonte)
    aparente = frequencia * (cima / baixo)
    formula = f"f' = f·(v {s_cima} vo) / (v {s_baixo} vf)"
    efeito = "igual ao emitido" if isclose(aparente, frequencia, rel_tol=1e-12) else "mais agudo que o emitido" if aparente > frequencia else "mais grave que o emitido"
    return Resposta(
        materia="fisica", titulo="Efeito Doppler", resultado=f"f' = {n(aparente)} Hz; Som {efeito}", formula=formula,
        dados={"f": f"{n(frequencia)} Hz", "v do som": f"{n(som)} m/s", "vf": f"{n(fonte)} m/s", "vo": f"{n(observador)} m/s"},
        passos=[
            f"Os dois estão parados, então a frequência não muda: {formula}" if fonte == observador == 0 else
            {
                "aproximacao": "Na aproximação, a frequência percebida aumenta: ",
                "afastamento": "No afastamento, a frequência percebida diminui: ",
                "fonte_atras": "A fonte vai em direção ao ouvinte (v - vf), e ele foge dela (v - vo): ",
                "ouvinte_atras": "A fonte foge do ouvinte (v + vf), e ele vai em direção a ela (v + vo): ",
            }[movimento] + formula,
            f"f' = {n(frequencia)}·({n(som)} {s_cima} {n(observador)}) / ({n(som)} {s_baixo} {n(fonte)}) = {n(aparente)} Hz",
        ],
        explicacao="Quando a fonte se aproxima, as ondas chegam mais juntas, e o som fica mais agudo; quando se afasta, mais grave, como a sirene de uma ambulância que passa. Se os dois vão no mesmo sentido, com a mesma velocidade, a distância não muda e o som chega igual. A frequência emitida não muda. O radar de trânsito usa o mesmo efeito.",
        valores={"frequencia": aparente},
    )


def resolver_harmonicos(
    tipo: Literal["corda", "aberto", "fechado"], comprimento: Numero, velocidade: Numero = 340,
    harmonico: Annotated[int, Field(ge=1, le=99)] = 1,
) -> Resposta:
    """Ondas estacionárias em cordas e tubos sonoros."""
    exigir_positivos(comprimento=comprimento, velocidade=velocidade)
    fechado = tipo == "fechado"
    if fechado and harmonico % 2 == 0:
        raise ErroCalculo("O tubo fechado só produz harmônicos ímpares: 1, 3, 5…")
    k = 4 if fechado else 2
    onda = k * comprimento / harmonico
    f = velocidade / onda
    nome = {"corda": "Corda fixa nas duas pontas", "aberto": "Tubo aberto", "fechado": "Tubo fechado em uma ponta"}[tipo]
    return Resposta(
        materia="fisica", titulo=nome, resultado=f"f = {n(f)} Hz; λ = {n(onda)} m", formula=f"λ = {k}·L / N; f = N·v / ({k}·L)",
        dados={"L": f"{n(comprimento)} m", "v": f"{n(velocidade)} m/s", "N": str(harmonico)},
        passos=[
            f"Comprimento de onda: λ = {k}·L / N = {k}·{n(comprimento)} / {harmonico} = {n(onda)} m",
            f"Frequência: f = v / λ = {n(velocidade)} / {agrupado(onda)} = {n(f)} Hz",
            f"Frequência fundamental (N = 1): {n(f / harmonico)} Hz",
        ],
        explicacao=(
            "O tubo fechado tem um nó na ponta fechada e um ventre na aberta: só produz harmônicos ímpares. "
            if fechado else "As duas pontas têm a mesma situação, então cabem 1, 2, 3… meias ondas no comprimento. "
        ) + "Quanto menor o comprimento, mais agudo é o som. Na corda, v é a velocidade da onda na própria corda; no tubo, a do som no ar.",
        valores={"frequencia": f, "comprimento_de_onda": onda},
    )


def resolver_foton(
    frequencia: Annotated[float, Field(gt=0, le=1e25, allow_inf_nan=False)] | None = None,
    comprimento: Numero | None = None, trabalho: Numero | None = None,
) -> Resposta:
    """Comprimento de onda em nm; função trabalho do metal em eV."""
    if (frequencia is None) == (comprimento is None):
        raise ErroCalculo("Informe a frequência ou o comprimento de onda, e deixe o outro em branco.")
    exigir_positivos(**{"comprimento de onda": comprimento, "função trabalho": trabalho})
    passos = []
    if frequencia is None:
        dados = {"λ": f"{n(comprimento)} nm"}
        frequencia = 3e8 / (comprimento * 1e-9)
        passos.append(f"f = c / λ = 3·10^8 / ({n(comprimento)}·10^-9) = {n(frequencia)} Hz")
    else:
        if frequencia < 1:
            raise ErroCalculo("A frequência deve ser de pelo menos 1 Hz.")
        dados = {"f": f"{n(frequencia)} Hz"}
    ev = 4.14e-15 * frequencia
    passos.append(f"E = h·f = 4,14·10^-15·{n(frequencia)} = {n(ev)} eV")
    passos.append(f"Em joules: {n(ev)}·1,6·10^-19 = {n(ev * 1.6e-19)} J")
    resultado, valores = f"E = {n(ev)} eV", {"frequencia": frequencia, "energia_ev": ev, "cinetica_ev": None}
    if trabalho is not None:
        dados["W"] = f"{n(trabalho)} eV"
        # A folga evita que E = W, na conta do computador, arranque elétrons com 10^-16 eV.
        if ev > trabalho * (1 + 1e-9):
            valores["cinetica_ev"] = ev - trabalho
            passos.append(f"Efeito fotoelétrico: Ec = E - W = {n(ev)} - {n(trabalho)} = {n(ev - trabalho)} eV")
            resultado += f"; Arranca elétrons com até {n(ev - trabalho)} eV"
        else:
            passos.append(f"E não passa de W = {n(trabalho)} eV: nenhum elétron é arrancado, por mais intensa que seja a luz")
            resultado += "; Não arranca elétrons desse metal"
    return Resposta(
        materia="fisica", titulo="Energia do fóton", resultado=resultado, formula="E = h·f; c = λ·f; Ec = E - W", dados=dados, passos=passos,
        explicacao="A luz troca energia em pacotes, os fótons. Quanto maior a frequência, maior a energia de cada um: por isso raios X e ultravioleta podem danificar células, e ondas de rádio, não. A constante de Planck é h = 4,14·10^-15 eV·s.",
        valores=valores,
    )
