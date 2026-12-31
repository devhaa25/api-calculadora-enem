"""Contagem de gametas e probabilidade entre os filhos de um casal."""

from fractions import Fraction
from math import comb, prod
from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import numero, para_float
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.genetica.cruzamento import contar, ler_genotipo, listar_gametas

Genotipo = Annotated[str, Field(min_length=1, max_length=20)]
MAX_GENES = 10
MAX_LISTADOS = 16
MAX_FILHOS = 20


def _contar_por_gene(pares1: list[str], pares2: list[str]) -> tuple[list[int], list[int]]:
    """Quantos genótipos e quantos fenótipos diferentes cada gene pode dar nos filhos."""
    genotipos, fenotipos = [], []
    for p1, p2 in zip(pares1, pares2):
        filhos = {"".join(sorted(a + b)) for a in p1 for b in p2}
        genotipos.append(len(filhos))
        fenotipos.append(len({f[0].isupper() for f in filhos}))
    return genotipos, fenotipos


def _multiplicar(fatores: list[int]) -> str:
    conta = "·".join(map(str, fatores))
    return f"{conta} = {prod(fatores)}" if len(fatores) > 1 else conta


def resolver_gametas(genotipo: Genotipo, genotipo2: Genotipo | None = None) -> Resposta:
    individuos = [ler_genotipo(genotipo, MAX_GENES)]
    if genotipo2 is not None:
        individuos.append(ler_genotipo(genotipo2, MAX_GENES))
        if [p[0].upper() for p in individuos[0]] != [p[0].upper() for p in individuos[1]]:
            raise ErroCalculo("Os dois indivíduos precisam ter os mesmos genes.")

    passos, tipos, listas = [], [], []
    for pares in individuos:
        nome, hetero = "".join(pares), [p for p in pares if p[0] != p[1]]
        n = len(hetero)
        tipos.append(2**n)
        passos.append(f"Pares heterozigotos de {nome}: {', '.join(hetero) or 'nenhum'}; então n = {n}")
        passos.append(f"Tipos de gametas de {nome}: 2^{n} = {2**n}")
        # Com muitos genes a lista ficaria enorme, e só a contagem interessa.
        listas.append(listar_gametas(pares) if 2**n <= MAX_LISTADOS else [])
        if listas[-1]:
            passos.append(f"São eles: {', '.join(listas[-1])}, cada um com probabilidade {Fraction(1, 2**n)}")

    resultado = contar(tipos[0], "tipo de gameta", "tipos de gametas")
    valores = {"tipos_de_gametas": tipos, "gametas": listas}
    if genotipo2 is None:
        dados = {"indivíduo": "".join(individuos[0])}
    else:
        dados = {f"indivíduo {i}": "".join(pares) for i, pares in enumerate(individuos, 1)}
        por_genotipo, por_fenotipo = _contar_por_gene(*individuos)
        combinacoes, genotipos, fenotipos = prod(tipos), prod(por_genotipo), prod(por_fenotipo)
        passos += [
            f"Combinações de gametas: {_multiplicar(tipos)}",
            f"Genótipos diferentes nos filhos (multiplicando os de cada gene): {_multiplicar(por_genotipo)}",
            f"Fenótipos diferentes, com dominância completa: {_multiplicar(por_fenotipo)}",
        ]
        resultado = (
            f"Indivíduo 1: {contar(tipos[0], 'tipo de gameta', 'tipos de gametas')}; Indivíduo 2: {contar(tipos[1], 'tipo de gameta', 'tipos de gametas')}; "
            f"{contar(combinacoes, 'combinação', 'combinações')} de gametas; "
            f"{contar(genotipos, 'genótipo possível', 'genótipos possíveis')} e {contar(fenotipos, 'fenótipo possível', 'fenótipos possíveis')} nos filhos"
        )
        valores |= {"combinacoes": combinacoes, "genotipos": genotipos, "fenotipos": fenotipos}
    return Resposta(
        materia="genetica", titulo="Tipos de gametas", resultado=resultado,
        formula="Tipos de gametas = 2^n, com n = número de pares heterozigotos",
        dados=dados, passos=passos,
        explicacao=(
            "Cada par heterozigoto (Aa) pode mandar dois alelos diferentes para o gameta, e cada par homozigoto (AA ou aa), só um. "
            "Por isso só os heterozigotos entram na conta. Vale para genes em cromossomos diferentes, que se separam de forma independente."
        ),
        valores=valores,
    )


def _ler_fracao(x: float) -> Fraction:
    """Recupera a fração digitada: 0,3333333333 volta a ser 1/3."""
    simples = Fraction(x).limit_denominator(1000)
    recuperou = abs(float(simples) - x) < 1e-9 and (simples != 0) == (x != 0) and (simples != 1) == (x != 1)
    return simples if recuperou else Fraction(str(x))


def _mostrar(f: Fraction) -> str:
    return str(f) if f.denominator <= 10**6 else numero(para_float(f))


def resolver_descendencia(
    chance: Numero, filhos: int, afetados: int,
    condicao: Literal["qualquer_ordem", "ordem_definida", "ao_menos"] = "qualquer_ordem",
    sexo: Literal["indiferente", "menina", "menino"] = "indiferente",
) -> Resposta:
    """Probabilidade de ter um número de filhos com uma característica, com ou sem ordem e sexo."""
    if not 0 <= chance <= 1:
        raise ErroCalculo("A probabilidade vai de 0 a 1. Escreva 1/4 ou 0,25, e não 25.")
    if not 1 <= filhos <= MAX_FILHOS:
        raise ErroCalculo(f"O número de filhos deve ser um inteiro de 1 a {MAX_FILHOS}.")
    if not 0 <= afetados <= filhos:
        raise ErroCalculo("O número de filhos com a característica deve ir de 0 até o total de filhos.")

    n, k = filhos, afetados
    p = _ler_fracao(chance)
    dados = {"p": _mostrar(p), "n": str(n), "k": str(k)}
    passos = []
    alvo = "com a característica"
    letra = "p"  # a chance de cada filho ser o caso pedido; com o sexo, s = p / 2
    if sexo != "indiferente":
        dados["sexo"] = sexo
        letra = "s"
        passos.append(f"Ser {sexo} e ter a característica: s = {_mostrar(p)} · 1/2 = {_mostrar(p / 2)}")
        p /= 2
        alvo = f"{sexo} {alvo}"
    q = 1 - p
    contrario = "não ter a característica" if sexo == "indiferente" else f"não ser {alvo}"
    passos.append(f"Probabilidade de cada filho {contrario}: q = 1 - {_mostrar(p)} = {_mostrar(q)}")

    def chance_de(i: int) -> Fraction:
        return comb(n, i) * p**i * q ** (n - i)

    def potencias(i: int) -> str:
        return f"({_mostrar(p)})^{i} · ({_mostrar(q)})^{n - i}"

    if condicao == "ordem_definida":
        total = p**k * q ** (n - k)
        formula = f"P = {letra}^k·q^(n - k)"
        passos.append(f"P = {potencias(k)} = {_mostrar(total)}")
        descricao = f"{k} de {contar(n, 'filho')}, em uma ordem definida"
        motivo = "Como a ordem dos nascimentos já está fixada, existe uma só sequência, e basta multiplicar."
    elif condicao == "qualquer_ordem":
        total = chance_de(k)
        formula = f"P = C(n,k)·{letra}^k·q^(n - k)"
        passos += [f"Ordens possíveis: C({n},{k}) = {comb(n, k)}", f"P = {comb(n, k)} · {potencias(k)} = {_mostrar(total)}"]
        descricao = f"exatamente {k} de {contar(n, 'filho')}, em qualquer ordem"
        motivo = "Como a ordem não importa, a probabilidade de uma sequência é multiplicada pelo número de sequências possíveis."
    else:
        menores = [chance_de(i) for i in range(k)]
        total = 1 - sum(menores, Fraction(0))
        formula = "P(ao menos k) = 1 - [P(0) + P(1) + ... + P(k - 1)]"
        passos += [f"P({i}) = {comb(n, i)} · {potencias(i)} = {_mostrar(f)}" for i, f in enumerate(menores)]
        if menores:
            passos.append(f"P = 1 - ({' + '.join(map(_mostrar, menores))}) = {_mostrar(total)}")
        else:
            passos.append("Ter ao menos 0 filhos com a característica é certo: P = 1")
        descricao = f"ao menos {k} de {contar(n, 'filho')}"
        motivo = "É mais simples calcular o que não serve (ter menos do que o pedido) e descontar de 1, que é o total."
    formula += f"; q = 1 - {letra}" + ("" if letra == "p" else "; s = p / 2")
    explicacao = f"Cada nascimento é independente: os filhos anteriores não mudam a chance do próximo. {motivo}"
    if sexo != "indiferente":
        explicacao += " O fator 1/2 do sexo só vale para genes autossômicos, que não dependem do sexo."
    return Resposta(
        materia="genetica", titulo="Probabilidade na descendência",
        resultado=f"P = {_mostrar(total)} = {numero(para_float(100 * total))}%; {descricao[0].upper() + descricao[1:]}{', ' if sexo == 'indiferente' else ': '}{alvo}",
        formula=formula, dados=dados, passos=passos, explicacao=explicacao,
        valores={"probabilidade": para_float(total), "fracao": _mostrar(total)},
    )
