"""Fórmulas da Química resolvidas pelo mecanismo comum de relações."""

from app.comum.relacoes import Relacao, Var


def _rel(grupo: str, rota: str, titulo: str, formula: str, explicacao: str, variaveis: list[Var], exemplo: dict, **k):
    return Relacao("quimica", grupo, rota, titulo, formula, explicacao, variaveis, exemplo, **k)


R = Var("r", "Constante dos gases", "R", "atm·L/(mol·K)", 1, padrao=0.082)
T = Var("t", "Temperatura", "T", "K", 1)
FATOR = Var("i", "Fator de Van't Hoff", "i", "", 1, padrao=1)
KELVIN = "Temperatura em kelvin (°C + 273). Deixe em branco 1 dos campos sem valor padrão."

RELACOES = [
    _rel("Transformações químicas", "clapeyron", "Equação de Clapeyron", "n = P·V / (R·T)",
         "A equação P·V = n·R·T vale para gases ideais. Com a pressão em atm e o volume em litros, R = 0,082.",
         [Var("n", "Quantidade de gás", "n", "mol", -1), Var("p", "Pressão", "P", "atm", 1), Var("v", "Volume", "V", "L", 1),
          Var("r", "Constante dos gases", "R", "atm·L/(mol·K)", -1, padrao=0.082), Var("t", "Temperatura", "T", "K", -1)],
         {"p": 2, "v": 41, "t": 500}, instrucao=KELVIN),
    _rel("Dinâmica das transformações químicas", "velocidade-media-reacao", "Velocidade média da reação", "v = Δ[X] / (a·Δt)",
         "Use o módulo da variação da concentração. Dividir pelo coeficiente (a) da substância dá a velocidade da reação, igual para todos os participantes.",
         [Var("v", "Velocidade média", "v", "mol/(L·min)", -1), Var("dc", "Variação da concentração", "Δ[X]", "mol/L", 1),
          Var("a", "Coeficiente da substância", "a", "", -1, padrao=1), Var("t", "Intervalo de tempo", "Δt", "min", -1)],
         {"dc": 4, "a": 2, "t": 10}),
    _rel("Transformações químicas e energia", "eletrolise", "Eletrólise (lei de Faraday)", "m = M·i·t / (z·F)",
         "A massa depositada é proporcional à carga elétrica (Q = i·t). F é a carga de 1 mol de elétrons e z, o número de elétrons por íon: 2 para Cu²⁺, 1 para Ag⁺.",
         [Var("m", "Massa depositada", "m", "g", -1), Var("molar", "Massa molar", "M", "g/mol", 1), Var("i", "Corrente", "i", "A", 1),
          Var("t", "Tempo", "t", "s", 1), Var("z", "Elétrons por íon", "z", "", -1), Var("f", "Constante de Faraday", "F", "C/mol", -1, padrao=96500)],
         {"molar": 108, "i": 10, "t": 9650, "z": 1}),
    _rel("Água", "coligativas", "Ebulioscopia e crioscopia", "ΔT = K·W·i",
         "A água com soluto ferve acima de 100 °C e congela abaixo de 0 °C. Para a água, K = 0,52 na ebulição e 1,86 no congelamento. O fator i é 1 para solutos moleculares e o número de íons para os iônicos totalmente dissociados (2 para NaCl).",
         [Var("dt", "Variação da temperatura", "ΔT", "°C", -1), Var("k", "Constante do solvente", "K", "°C·kg/mol", 1), Var("w", "Molalidade", "W", "mol/kg", 1), FATOR],
         {"k": 0.52, "w": 5, "i": 2}),
    _rel("Água", "pressao-osmotica", "Pressão osmótica", "π = ℳ·R·T·i",
         "É a pressão que impede a passagem do solvente pela membrana semipermeável. Aplicar pressão maior que ela é a osmose reversa, usada para dessalinizar a água.",
         [Var("pressao", "Pressão osmótica", "π", "atm", -1), Var("m", "Molaridade", "ℳ", "mol/L", 1), R, T, FATOR],
         {"m": 1, "t": 300}, instrucao=KELVIN),
    _rel("Água", "titulacao", "Titulação ácido-base", "Cₐ = Cᵦ·Vᵦ·y / (Vₐ·x)",
         "No ponto de equivalência, os mols de H⁺ do ácido são iguais aos de OH⁻ da base: Cₐ·Vₐ·x = Cᵦ·Vᵦ·y. x é o número de H⁺ ionizáveis do ácido (1 no HCl, 2 no H2SO4) e y, o de OH⁻ da base (1 no NaOH, 2 no Ca(OH)2). O índice a indica o ácido e o β, a base.",
         [Var("ca", "Concentração do ácido", "Cₐ", "mol/L", -1), Var("va", "Volume do ácido", "Vₐ", "mL", -1),
          Var("x", "H⁺ por ácido", "x", "", -1, padrao=1), Var("cb", "Concentração da base", "Cᵦ", "mol/L", 1),
          Var("vb", "Volume da base", "Vᵦ", "mL", 1), Var("y", "OH⁻ por base", "y", "", 1, padrao=1)],
         {"va": 20, "x": 2, "cb": 0.1, "vb": 40}, instrucao="Deixe em branco 1 campo, entre os que não vêm preenchidos."),
    _rel("Transformações químicas", "volume-molar", "Volume molar dos gases", "n = V / Vm",
         "Pelo princípio de Avogadro, 1 mol de qualquer gás ocupa o mesmo volume, nas mesmas condições: 22,4 L a 0 °C e 1 atm. A 25 °C e 1 atm, são cerca de 24,5 L.",
         [Var("n", "Quantidade de gás", "n", "mol", -1), Var("v", "Volume", "V", "L", 1), Var("vm", "Volume molar", "Vm", "L/mol", -1, padrao=22.4)],
         {"v": 44.8}, instrucao="Deixe em branco a quantidade ou o volume."),
    _rel("Água", "porcentagem-em-massa", "Porcentagem em massa: título e pureza", "p = 100·m₁ / m",
         "No título, a parte é o soluto e o total é a solução (soluto mais solvente): o soro fisiológico tem 0,9% de NaCl. Na pureza, a parte é a substância pura e o total é a amostra. Só a parte pura reage: use a massa pura no cálculo estequiométrico.",
         [Var("p", "Título ou pureza", "p", "%", -1, maximo=100), Var("m1", "Massa do soluto ou da parte pura", "m₁", "g", 1), Var("m", "Massa da solução ou da amostra", "m", "g", -1)],
         {"m1": 20, "m": 200}, constante=(100, "100")),
    _rel("Relações da Química com as tecnologias, a sociedade e o meio ambiente", "partes-por-milhao", "Partes por milhão (ppm)", "C = m₁ / m",
         "1 ppm é 1 mg de soluto em cada 1 kg de solução. Como 1 L de água tem cerca de 1 kg, em soluções aquosas diluídas 1 ppm é 1 mg/L. É a unidade usada para poluentes e para o flúor da água. 1% = 10 000 ppm.",
         [Var("c", "Concentração", "C", "ppm", -1, maximo=1e6), Var("m1", "Massa do soluto", "m₁", "mg", 1), Var("m", "Massa da solução", "m", "kg", -1)],
         {"m1": 6, "m": 2}),
    _rel("Compostos de Carbono", "grau-de-polimerizacao", "Grau de polimerização", "n = Mp / Mm",
         "Um polímero é formado por muitas unidades pequenas, os monômeros. O polietileno vem do eteno (28 g/mol). Vale para os polímeros de adição; nos de condensação, como o náilon, sai água, e se usa a massa da unidade que se repete.",
         [Var("n", "Número de monômeros", "n", "", -1), Var("mp", "Massa molar do polímero", "Mp", "g/mol", 1), Var("mm", "Massa molar do monômero", "Mm", "g/mol", -1)],
         {"mp": 56000, "mm": 28}),
]
