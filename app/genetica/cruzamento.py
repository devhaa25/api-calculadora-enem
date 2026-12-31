"""Cruzamentos mendelianos (1ª e 2ª leis) com dominância completa."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import lcm

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Resposta

MAX_GENES = 4


def ler_genotipo(texto: str, limite: int = MAX_GENES, ordem_escrita: bool = False) -> list[str]:
    """Separa 'AaBb' em ['Aa', 'Bb'], com o alelo dominante primeiro e os genes em ordem alfabética ou na ordem escrita."""
    texto = "".join(texto.split())
    if not texto or len(texto) % 2 or not (texto.isascii() and texto.isalpha()):
        raise ErroCalculo("Genótipo inválido. Use duas letras por gene, como Aa ou AaBb.")
    pares = ["".join(sorted(texto[i : i + 2])) for i in range(0, len(texto), 2)]
    genes = [p[0].upper() for p in pares]
    if any(p[0].upper() != p[1].upper() for p in pares) or len(set(genes)) != len(genes):
        raise ErroCalculo("Cada gene deve ter duas letras iguais (AA, Aa ou aa) e aparecer uma só vez.")
    if len(pares) > limite:
        raise ErroCalculo(f"O limite é de {limite} genes por cruzamento.")
    return pares if ordem_escrita else sorted(pares, key=str.upper)


def listar_gametas(pares: list[str]) -> list[str]:
    # dict.fromkeys remove repetidos: AA produz só o gameta A.
    return ["".join(g) for g in product(*(dict.fromkeys(p) for p in pares))]


def _descendente(g1: str, g2: str) -> str:
    return "".join("".join(sorted(alelos)) for alelos in zip(g1, g2))


def _fenotipo(genotipo: str) -> str:
    """'AaBb' vira 'A_B_': basta um alelo dominante para expressar a característica."""
    pares = (genotipo[i : i + 2] for i in range(0, len(genotipo), 2))
    return "".join(p[0] + "_" if p[0].isupper() else p for p in pares)


def contar(n: int, um: str, varios: str = "") -> str:
    """'1 gene', '2 genes'. O plural só é informado quando não basta juntar um s."""
    return f"{n} {um if n == 1 else varios or um + 's'}"


def com_porcentagem(f: Fraction) -> str:
    """1/4 (25%). Nada ou tudo fica só em porcentagem, para o 1 não parecer uma contagem."""
    porcento = f"{numero(float(100 * f))}%"
    return porcento if f.denominator == 1 else f"{f} ({porcento})"


def listar(fracoes: dict[str, Fraction]) -> str:
    return ", ".join(f"{f} {nome}" for nome, f in fracoes.items())


@dataclass
class Prole:
    pai1: str
    pai2: str
    gametas1: list[str]
    gametas2: list[str]
    quadro: list[list[str]]
    genotipos: dict[str, Fraction]


def cruzar(genotipo1: str, genotipo2: str, ordem_escrita: bool = False) -> Prole:
    """Com `ordem_escrita`, os genes seguem a ordem do primeiro genótipo, e não a alfabética."""
    pares1, pares2 = ler_genotipo(genotipo1, ordem_escrita=ordem_escrita), ler_genotipo(genotipo2)
    genes = [p[0].upper() for p in pares1]
    if sorted(genes) != [p[0].upper() for p in pares2]:
        raise ErroCalculo("Os dois indivíduos precisam ter os mesmos genes.")
    pares2.sort(key=lambda p: genes.index(p[0].upper()))

    gametas1, gametas2 = listar_gametas(pares1), listar_gametas(pares2)
    quadro = [[_descendente(g1, g2) for g2 in gametas2] for g1 in gametas1]

    contagem = Counter(genotipo for linha in quadro for genotipo in linha)
    total = len(gametas1) * len(gametas2)
    genotipos = {g: Fraction(n, total) for g, n in sorted(contagem.items())}
    return Prole("".join(pares1), "".join(pares2), gametas1, gametas2, quadro, genotipos)


def resolver(genotipo1: str, genotipo2: str) -> Resposta:
    prole = cruzar(genotipo1, genotipo2)
    pai1, pai2, genotipos = prole.pai1, prole.pai2, prole.genotipos
    gametas1, gametas2 = prole.gametas1, prole.gametas2
    fenotipos: dict[str, Fraction] = {}
    for g, fracao in genotipos.items():
        fenotipos[_fenotipo(g)] = fenotipos.get(_fenotipo(g), Fraction(0)) + fracao
    fenotipos = dict(sorted(fenotipos.items()))

    mmc = lcm(*(f.denominator for f in fenotipos.values()))
    proporcao = " : ".join(str(int(f * mmc)) for f in fenotipos.values())

    if len(pai1) == 2:
        lei = "1ª lei de Mendel"
        explicacao = "Pela 1ª lei de Mendel, os dois alelos de um gene se separam na formação dos gametas."
    else:
        lei = "2ª lei de Mendel"
        explicacao = (
            "Pela 2ª lei de Mendel, genes em cromossomos diferentes se separam de forma independente, "
            "por isso todas as combinações de gametas são igualmente prováveis."
        )
    explicacao += " O cálculo considera dominância completa; o símbolo _ indica qualquer alelo (A_ = AA ou Aa)."

    resultado = f"Fenótipos: {listar(fenotipos)}; Proporção {proporcao}"
    # Com três genes ou mais, a lista de genótipos ficaria enorme: eles continuam no passo a passo.
    if len(genotipos) <= 9:
        resultado += f"; Genótipos: {listar(genotipos)}"

    return Resposta(
        materia="genetica",
        titulo=f"Cruzamento ({lei})",
        resultado=resultado,
        formula="P = casos favoráveis / total de combinações do quadro de Punnett",
        dados={"indivíduo 1": pai1, "indivíduo 2": pai2},
        passos=[
            f"Gametas de {pai1}: {', '.join(gametas1)}",
            f"Gametas de {pai2}: {', '.join(gametas2)}",
            f"Quadro de Punnett: {len(gametas1)} × {len(gametas2)} = {len(gametas1) * len(gametas2)} combinações",
            f"Genótipos: {listar(genotipos)}",
            f"Fenótipos: {listar(fenotipos)}",
        ],
        explicacao=explicacao,
        valores={
            "gametas1": gametas1,
            "gametas2": gametas2,
            "quadro": prole.quadro,
            "genotipos": {g: str(f) for g, f in genotipos.items()},
            "fenotipos": {g: str(f) for g, f in fenotipos.items()},
        },
    )
