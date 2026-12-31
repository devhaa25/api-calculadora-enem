"""Mol e número de partículas, composição percentual, fórmula mínima e molecular."""

import re
from typing import Annotated

from pydantic import Field

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Lista, Numero, Resposta, Texto
from app.comum.validacao import exigir_positivos
from app.quimica.formula import MASSAS, calcular_massa_molar, contar_atomos, normalizar

AVOGADRO = 6.02e23
MAIOR_MULTIPLICADOR = 12
MAIOR_INDICE = 200

n = numero
# Numero vai só até 1e12, pouco para contar partículas.
Particulas = Annotated[float, Field(ge=1, le=1e36, allow_inf_nan=False)]


def resolver_quantidade(
    formula: Texto, massa: Numero | None = None, mol: Numero | None = None, particulas: Particulas | None = None
) -> Resposta:
    if [massa, mol, particulas].count(None) != 2:
        raise ErroCalculo("Informe exatamente 1 destes dados: massa, quantidade em mol ou número de partículas.")
    exigir_positivos(massa=massa, mol=mol)
    atomos = contar_atomos(formula)
    substancia, molar = normalizar(formula), calcular_massa_molar(formula)
    passos = [f"Massa molar de {substancia}: M = {n(molar)} g/mol"]
    if massa is not None:
        dado = {"m": f"{n(massa)} g"}
        mol = massa / molar
        passos.append(f"n = m / M = {n(massa)} / {n(molar)} = {n(mol)} mol")
    elif particulas is not None:
        dado = {"N": n(particulas)}
        mol = particulas / AVOGADRO
        passos.append(f"n = N / (6,02·10^23) = {n(particulas)} / (6,02·10^23) = {n(mol)} mol")
    else:
        dado = {"n": f"{n(mol)} mol"}
    if massa is None:
        massa = mol * molar
        passos.append(f"m = n·M = {n(mol)}·{n(molar)} = {n(massa)} g")
    if particulas is None:
        particulas = mol * AVOGADRO
        passos.append(f"N = n·6,02·10^23 = {n(mol)}·6,02·10^23 = {n(particulas)} partículas")
    por_particula = sum(atomos.values())
    total = particulas * por_particula
    if por_particula > 1:
        passos.append(f"Cada {substancia} tem {n(por_particula)} átomos: total = {n(particulas)}·{n(por_particula)} = {n(total)} átomos")
    linhas = {"m": f"m = {n(massa)} g", "n": f"n = {n(mol)} mol", "N": f"N = {n(particulas)} partículas"}
    return Resposta(
        materia="quimica", titulo="Massa, mol e número de partículas",
        resultado="; ".join(linha for simbolo, linha in linhas.items() if simbolo not in dado),
        formula="n = m / M; N = n·6,02·10^23", dados={"substância": substancia, **dado}, passos=passos,
        explicacao=(
            "O mol é uma quantidade fixa, como a dúzia: 6,02·10^23 partículas (constante de Avogadro). "
            "As partículas são moléculas nas substâncias moleculares, átomos nos metais e conjuntos de íons nas iônicas. Alguns exercícios arredondam para 6·10^23."
        ),
        valores={"massa": massa, "mol": mol, "particulas": particulas, "atomos": total, "massa_molar": molar},
    )


def resolver_composicao(formula: Texto, massa: Numero | None = None) -> Resposta:
    exigir_positivos(massa=massa)
    atomos = contar_atomos(formula)
    substancia = normalizar(formula)
    parcelas = {e: q * MASSAS[e] for e, q in atomos.items()}
    molar = sum(parcelas.values())
    porcentagens = {e: 100 * p / molar for e, p in parcelas.items()}
    passos = [
        "Massa de cada elemento em 1 mol: " + ", ".join(f"{e} = {n(atomos[e])}·{n(MASSAS[e])} = {n(p)} g" for e, p in parcelas.items()),
        f"Massa molar: M = {' + '.join(map(n, parcelas.values()))} = {n(molar)} g/mol",
        *(f"%{e} = 100·{n(p)} / {n(molar)} = {n(porcentagens[e])}%" for e, p in parcelas.items()),
    ]
    dados = {"fórmula": substancia}
    massas = None
    if massa is not None:
        dados["massa da amostra"] = f"{n(massa)} g"
        massas = {e: massa * p / 100 for e, p in porcentagens.items()}
        passos += [f"Massa de {e} na amostra: {n(porcentagens[e])}·{n(massa)} / 100 = {n(m)} g" for e, m in massas.items()]
    return Resposta(
        materia="quimica", titulo="Massa molar e composição percentual",
        resultado=f"M = {n(molar)} g/mol; "
        + "; ".join(f"{e} = {n(round(p, 2) if p >= 0.01 else p)}%" + (f", ou {n(massas[e])} g na amostra" if massas else "") for e, p in porcentagens.items()),
        formula="M = soma de (quantidade de átomos × massa atômica); Porcentagem do elemento = 100·(massa do elemento em 1 mol) / M", dados=dados, passos=passos,
        explicacao=(
            "A massa molar é a massa de 1 mol da substância (cerca de 6,02·10^23 partículas). "
            "Pela lei de Proust, a proporção em massa entre os elementos é sempre a mesma, qualquer que seja o tamanho da amostra. "
            "Muitos exercícios arredondam as massas atômicas (O = 16, por exemplo), então o gabarito pode diferir um pouco."
        ),
        valores={"porcentagens": porcentagens, "massa_molar": molar, "massas": massas, "atomos": atomos},
    )


def _multiplicador(razoes: list[float]) -> int:
    """Menor inteiro que torna as razões inteiras, com folga para dados arredondados."""
    for k in range(1, MAIOR_MULTIPLICADOR + 1):
        if all(abs(k * r - round(k * r)) <= min(0.04 * r, 0.15) for r in razoes):
            return k
    raise ErroCalculo("As quantidades não formam uma proporção de números inteiros. Confira os valores e se falta algum elemento.")


def _escrever(indices: dict[str, int]) -> str:
    return "".join(e + (str(i) if i > 1 else "") for e, i in indices.items())


def resolver_formula_minima(elementos: Texto, massas: Lista, massa_molar: Numero | None = None) -> Resposta:
    simbolos = [s for s in re.split(r"[;,\s]+", elementos) if s]
    for s in simbolos:
        if s not in MASSAS:
            raise ErroCalculo(f"O elemento '{s}' não existe na tabela periódica. Escreva os símbolos separados por ponto e vírgula: C; H; O.")
    if len(simbolos) < 2 or len(set(simbolos)) != len(simbolos):
        raise ErroCalculo("Informe ao menos 2 elementos, sem repetir.")
    if len(massas) != len(simbolos):
        raise ErroCalculo("Informe uma porcentagem ou massa para cada elemento, na mesma ordem.")
    for m in massas:
        exigir_positivos(**{"porcentagem ou massa": m})
    exigir_positivos(**{"massa molar": massa_molar})

    mols = {s: m / MASSAS[s] for s, m in zip(simbolos, massas)}
    menor = min(mols.values())
    razoes = {s: q / menor for s, q in mols.items()}
    k = _multiplicador(list(razoes.values()))
    indices = {s: round(k * r) for s, r in razoes.items()}
    if max(indices.values()) > MAIOR_INDICE:
        raise ErroCalculo("A proporção entre os elementos é grande demais para uma fórmula. Confira os valores.")
    minima = _escrever(indices)
    molar_minima = calcular_massa_molar(minima)
    passos = [
        *(f"n({s}) = {n(m)} / {n(MASSAS[s])} = {n(mols[s])} mol" for s, m in zip(simbolos, massas)),
        f"Dividindo pelo menor ({n(menor)}): " + ", ".join(f"{s} = {n(round(r, 3))}" for s, r in razoes.items()),
    ]
    if k > 1:
        passos.append(f"Multiplicando por {k} para obter inteiros: " + ", ".join(f"{s} = {n(round(k * r, 3))}" for s, r in razoes.items()))
    passos.append(f"Arredondando, a fórmula mínima é {minima}, de massa {n(molar_minima)} g/mol")
    dados = {s: n(m) for s, m in zip(simbolos, massas)}
    resultado, molecular = f"Fórmula mínima: {minima}", None
    if massa_molar is not None:
        dados["M"] = f"{n(massa_molar)} g/mol"
        razao = massa_molar / molar_minima
        fator = round(razao)
        if fator < 1 or abs(razao - fator) > 0.05 * fator or fator * max(indices.values()) > 10 * MAIOR_INDICE:
            raise ErroCalculo(f"A massa molar deve ser um múltiplo da massa da fórmula mínima ({minima}: {n(molar_minima)} g/mol). Confira os valores.")
        molecular = _escrever({s: i * fator for s, i in indices.items()})
        passos.append(f"Quantas vezes a mínima cabe na molecular: {n(massa_molar)} / {n(molar_minima)} = {n(razao)}, ou seja, {fator}")
        passos.append(f"Multiplicando os índices por {fator}: {molecular}")
        resultado += f"; Fórmula molecular: {molecular}"
    return Resposta(
        materia="quimica", titulo="Fórmula mínima e molecular", resultado=resultado,
        formula="n = m / massa atômica; Fórmula molecular = fórmula mínima × (M / M da mínima)", dados=dados, passos=passos,
        explicacao=(
            "Com porcentagens, imagine 100 g da substância: cada % vira gramas. A fórmula mínima é a menor proporção inteira entre os átomos; a molecular é um múltiplo dela. "
            "Pequenas diferenças vêm de dados arredondados."
        ),
        valores={"minima": minima, "molecular": molecular, "indices": indices, "massa_minima": molar_minima},
    )
