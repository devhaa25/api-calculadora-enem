"""Fórmulas da Química resolvidas pelo mecanismo comum de relações."""

from app.comum.relacoes import Relacao, Var


def _rel(grupo: str, rota: str, titulo: str, formula: str, explicacao: str, variaveis: list[Var], exemplo: dict, **k):
    return Relacao("quimica", grupo, rota, titulo, formula, explicacao, variaveis, exemplo, **k)


R = Var("r", "Constante dos gases", "R", "atm·L/(mol·K)", 1, padrao=0.082)
T = Var("t", "Temperatura", "T", "K", 1)
FATOR = Var("i", "Fator de Van't Hoff", "i", "", 1, padrao=1)
KELVIN = "Temperatura em kelvin (°C + 273). Deixe em branco 1 dos campos sem valor padrão."

RELACOES = [
    _rel("Gases", "clapeyron", "Equação de Clapeyron", "n = P·V / (R·T)",
         "A equação P·V = n·R·T vale para gases ideais. Com a pressão em atm e o volume em litros, R = 0,082.",
         [Var("n", "Quantidade de gás", "n", "mol", -1), Var("p", "Pressão", "P", "atm", 1), Var("v", "Volume", "V", "L", 1),
          Var("r", "Constante dos gases", "R", "atm·L/(mol·K)", -1, padrao=0.082), Var("t", "Temperatura", "T", "K", -1)],
         {"p": 2, "v": 12.3, "t": 300}, instrucao=KELVIN),
    _rel("Reações", "velocidade-media-reacao", "Velocidade média da reação", "v = Δ[X] / (a·Δt)",
         "Use o módulo da variação da concentração. Dividir pelo coeficiente (a) da substância dá a velocidade da reação, igual para todos os participantes.",
         [Var("v", "Velocidade média", "v", "mol/(L·min)", -1), Var("dc", "Variação da concentração", "Δ[X]", "mol/L", 1),
          Var("a", "Coeficiente da substância", "a", "", -1, padrao=1), Var("t", "Intervalo de tempo", "Δt", "min", -1)],
         {"dc": 0.6, "a": 2, "t": 10}),
    _rel("Eletroquímica", "eletrolise", "Eletrólise (lei de Faraday)", "m = M·i·t / (z·F)",
         "A massa depositada é proporcional à carga elétrica (Q = i·t). F é a carga de 1 mol de elétrons e z, o número de elétrons por íon: 2 para Cu²⁺, 1 para Ag⁺.",
         [Var("m", "Massa depositada", "m", "g", -1), Var("molar", "Massa molar", "M", "g/mol", 1), Var("i", "Corrente", "i", "A", 1),
          Var("t", "Tempo", "t", "s", 1), Var("z", "Elétrons por íon", "z", "", -1), Var("f", "Constante de Faraday", "F", "C/mol", -1, padrao=96500)],
         {"molar": 63.5, "i": 10, "t": 1930, "z": 2}),
    _rel("Soluções", "coligativas", "Ebulioscopia e crioscopia", "ΔT = K·W·i",
         "A água com soluto ferve acima de 100 °C e congela abaixo de 0 °C. Para a água, K = 0,52 na ebulição e 1,86 no congelamento. O fator i é 1 para solutos moleculares e o número de íons para os iônicos totalmente dissociados (2 para NaCl).",
         [Var("dt", "Variação da temperatura", "ΔT", "°C", -1), Var("k", "Constante do solvente", "K", "°C·kg/mol", 1), Var("w", "Molalidade", "W", "mol/kg", 1), FATOR],
         {"k": 0.52, "w": 1, "i": 2}),
    _rel("Soluções", "pressao-osmotica", "Pressão osmótica", "π = ℳ·R·T·i",
         "É a pressão que impede a passagem do solvente pela membrana semipermeável. Aplicar pressão maior que ela é a osmose reversa, usada para dessalinizar a água.",
         [Var("pressao", "Pressão osmótica", "π", "atm", -1), Var("m", "Molaridade", "ℳ", "mol/L", 1), R, T, FATOR],
         {"m": 0.15, "t": 310, "i": 2}, instrucao=KELVIN),
    _rel("Soluções", "titulacao", "Titulação ácido-base", "Cₐ = Cᵦ·Vᵦ·y / (Vₐ·x)",
         "No ponto de equivalência, os mols de H⁺ do ácido são iguais aos de OH⁻ da base: Cₐ·Vₐ·x = Cᵦ·Vᵦ·y. x é o número de H⁺ ionizáveis do ácido (1 no HCl, 2 no H2SO4) e y, o de OH⁻ da base (1 no NaOH, 2 no Ca(OH)2). O índice a indica o ácido e o β, a base.",
         [Var("ca", "Concentração do ácido", "Cₐ", "mol/L", -1), Var("va", "Volume do ácido", "Vₐ", "mL", -1),
          Var("x", "H⁺ por ácido", "x", "", -1, padrao=1), Var("cb", "Concentração da base", "Cᵦ", "mol/L", 1),
          Var("vb", "Volume da base", "Vᵦ", "mL", 1), Var("y", "OH⁻ por base", "y", "", 1, padrao=1)],
         {"va": 25, "x": 2, "cb": 0.1, "vb": 50}, instrucao="Deixe em branco 1 campo, entre os que não vêm preenchidos."),
]
