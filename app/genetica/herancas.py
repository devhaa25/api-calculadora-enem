"""Herança quantitativa, alelos múltiplos e heranças que dependem do sexo."""

from collections import Counter
from fractions import Fraction
from math import comb
from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.genetica.cruzamento import com_porcentagem, contar, cruzar, listar
from app.genetica.interacoes import resolver_aditivos

Genotipo = Annotated[str, Field(min_length=1, max_length=20)]
MAX_GENES = 10


def resolver_efeito(
    minimo: Numero, maximo: Numero, genes: int | None = None, fenotipos: int | None = None, alelos: int | None = None
) -> Resposta:
    """Efeito de cada alelo aditivo, a partir dos valores extremos (aabb e AABB)."""
    if (genes is None) == (fenotipos is None):
        raise ErroCalculo("Informe só o número de pares de genes, ou só o número de fenótipos.")
    if maximo <= minimo:
        raise ErroCalculo("O valor máximo deve ser maior que o mínimo.")
    dados = {"mínimo": numero(minimo), "máximo": numero(maximo)}
    if genes is None:
        if fenotipos % 2 == 0 or not 3 <= fenotipos <= 2 * MAX_GENES + 1:
            raise ErroCalculo(f"O número de fenótipos é 2·n + 1: deve ser ímpar, de 3 a {2 * MAX_GENES + 1}.")
        genes = (fenotipos - 1) // 2
        dados["fenótipos"] = str(fenotipos)
        passos = [f"Fenótipos = 2·n + 1, então n = ({fenotipos} - 1) / 2 = {genes}"]
    else:
        if not 1 <= genes <= MAX_GENES:
            raise ErroCalculo(f"O número de pares de genes deve ser um inteiro de 1 a {MAX_GENES}.")
        dados["pares de genes"] = str(genes)
        passos = [f"Fenótipos = 2·n + 1 = 2·{genes} + 1 = {2 * genes + 1}"]
    total = 2 * genes
    if alelos is not None and not 0 <= alelos <= total:
        raise ErroCalculo(f"Com {contar(genes, 'par', 'pares')} de genes, os alelos aditivos vão de 0 a {total}.")

    efeito = (maximo - minimo) / total
    classes = [
        {"alelos": k, "valor": minimo + k * efeito, "proporcao": str(Fraction(comb(total, k), 4**genes))} for k in range(total + 1)
    ]
    passos += [
        f"Efeito de cada alelo aditivo: ({numero(maximo)} - {par(minimo)}) / (2·{genes}) = {numero(efeito)}",
        "Valor conforme o número de alelos aditivos: " + "; ".join(f"{c['alelos']} → {numero(c['valor'])}" for c in classes),
    ]
    resultado = f"Cada alelo aditivo soma {numero(efeito)}; São {total + 1} fenótipos possíveis"
    valores = {"efeito": efeito, "genes": genes, "fenotipos": total + 1, "classes": classes}
    if alelos is not None:
        valor = classes[alelos]["valor"]
        dados["alelos aditivos"] = str(alelos)
        passos.append(f"Com {contar(alelos, 'alelo aditivo', 'alelos aditivos')}: {numero(minimo)} + {alelos}·{numero(efeito)} = {numero(valor)}")
        resultado += f"; Com {contar(alelos, 'alelo aditivo', 'alelos aditivos')}, o valor é {numero(valor)}"
        valores["valor"] = valor
    proporcao = " : ".join(str(comb(total, k)) for k in range(total + 1))
    passos.append(f"No cruzamento entre heterozigotos para todos os genes, a proporção é {proporcao}, em um total de 4^{genes} = {4**genes}")
    return Resposta(
        materia="genetica", titulo="Herança quantitativa", resultado=resultado,
        formula="Efeito de cada alelo = (máximo - mínimo) / (2·n); Fenótipos = 2·n + 1",
        dados=dados, passos=passos,
        explicacao=(
            "Na herança quantitativa (poligênica), cada alelo aditivo, escrito com letra maiúscula, soma o mesmo valor ao mínimo. "
            "O fenótipo depende de quantos alelos aditivos há, não de quais: AAbb, AaBb e aaBB são iguais. "
            "O ambiente também influencia características como a altura e o peso, mas não entra nesta conta."
        ),
        valores=valores,
    )


def resolver_quantitativa(
    calculo: Literal["efeito", "cruzamento"],
    minimo: Numero | None = None, maximo: Numero | None = None,
    genes: int | None = None, fenotipos: int | None = None, alelos: int | None = None,
    genotipo1: Genotipo | None = None, genotipo2: Genotipo | None = None,
) -> Resposta:
    """Efeito de cada alelo ou proporção da prole de um cruzamento."""
    if calculo == "cruzamento":
        if genotipo1 is None or genotipo2 is None:
            raise ErroCalculo("Informe os genótipos dos dois indivíduos, como AaBb e AaBb.")
        return resolver_aditivos(genotipo1, genotipo2)
    if minimo is None or maximo is None:
        raise ErroCalculo("Informe o valor mínimo e o valor máximo.")
    return resolver_efeito(minimo, maximo, genes, fenotipos, alelos)


# Do mais dominante para o mais recessivo: símbolo e pelagem.
PELAGEM = {"C": ("C", "selvagem (aguti)"), "cch": ("cᶜʰ", "chinchila"), "ch": ("cʰ", "himalaia"), "c": ("c", "albino")}
DOMINANCIA = list(PELAGEM)
GenotipoCoelho = Literal["C/C", "C/cch", "C/ch", "C/c", "cch/cch", "cch/ch", "cch/c", "ch/ch", "ch/c", "c/c"]


def _simbolo(*alelos: str) -> str:
    return "".join(PELAGEM[a][0] for a in sorted(alelos, key=DOMINANCIA.index))


def _pelagem(*alelos: str) -> str:
    return PELAGEM[min(alelos, key=DOMINANCIA.index)][1]


def resolver_alelos_multiplos(genotipo1: GenotipoCoelho, genotipo2: GenotipoCoelho) -> Resposta:
    pais = [genotipo1.split("/"), genotipo2.split("/")]
    # dict.fromkeys remove repetidos: cc produz só o gameta c.
    gametas1, gametas2 = (list(dict.fromkeys(p)) for p in pais)
    genotipos: Counter = Counter()
    fenotipos: Counter = Counter()
    parte = Fraction(1, len(gametas1) * len(gametas2))
    for a in gametas1:
        for b in gametas2:
            genotipos[_simbolo(a, b)] += parte
            fenotipos[_pelagem(a, b)] += parte
    simbolos1, simbolos2 = ([_simbolo(a) for a in g] for g in (gametas1, gametas2))
    return Resposta(
        materia="genetica", titulo="Alelos múltiplos: pelagem de coelhos", resultado=f"Pelagem: {listar(fenotipos)}",
        formula="Dominância: C > cᶜʰ > cʰ > c",
        dados={f"coelho {i}": f"{_simbolo(*p)}, {_pelagem(*p)}" for i, p in enumerate(pais, 1)},
        passos=[
            f"Gametas de {_simbolo(*pais[0])}: {', '.join(simbolos1)}",
            f"Gametas de {_simbolo(*pais[1])}: {', '.join(simbolos2)}",
            f"Genótipos: {listar(genotipos)}",
            f"Em cada genótipo aparece a pelagem do alelo mais dominante: {listar(fenotipos)}",
        ],
        explicacao=(
            "Há quatro alelos para o mesmo gene na população, mas cada coelho tem só dois deles. "
            "C (selvagem) domina todos; cᶜʰ (chinchila) domina cʰ e c; cʰ (himalaia) domina só c (albino). "
            "Com esses alelos, existem 10 genótipos e 4 fenótipos."
        ),
        valores={
            "gametas1": simbolos1, "gametas2": simbolos2,
            "quadro": [[_simbolo(a, b) for b in gametas2] for a in gametas1],
            "genotipos": {g: str(f) for g, f in genotipos.items()},
            "fenotipos": {g: str(f) for g, f in fenotipos.items()},
        },
    )


def _restrita_ao_y(pai_afetado: bool) -> Resposta:
    filhos = Fraction(int(pai_afetado))
    return Resposta(
        materia="genetica", titulo="Herança restrita ao sexo (cromossomo Y)",
        resultado=f"Filhas afetadas: 0%; Filhos homens afetados: {com_porcentagem(filhos)}; Total de afetados: {com_porcentagem(filhos / 2)}",
        formula="Filho homem = X da mãe + Y do pai",
        dados={"pai com a característica": "sim" if pai_afetado else "não"},
        passos=[
            "As filhas recebem o X do pai, e não o Y: nenhuma tem o gene",
            f"Todos os filhos homens recebem o Y do pai: afetados = {filhos}",
            f"No total: (0 + {filhos}) / 2 = {filhos / 2}",
        ],
        explicacao=(
            "Genes que só existem no cromossomo Y passam do pai para todos os filhos homens (herança holândrica). "
            "Um exemplo é o gene SRY, que determina a formação dos testículos. Não há dominância, pois o homem tem um só Y."
        ),
        valores={"afetadas_entre_filhas": "0", "afetados_entre_filhos": str(filhos), "afetados_total": str(filhos / 2)},
    )


def resolver_sexo(
    tipo: Literal["influenciada", "restrita_y"], mae: Genotipo | None = None, pai: Genotipo | None = None,
    pai_afetado: Literal["sim", "nao"] = "sim",
) -> Resposta:
    """Calvície (gene autossômico, dominante só nos homens) ou gene exclusivo do cromossomo Y."""
    if tipo == "restrita_y":
        return _restrita_ao_y(pai_afetado == "sim")
    if mae is None or pai is None:
        raise ErroCalculo("Informe o genótipo da mãe e o do pai, como Cc.")
    prole = cruzar(mae, pai)
    if len(prole.pai1) != 2:
        raise ErroCalculo("Use apenas um gene, como Cc × Cc.")
    dominante = prole.pai1[0].upper()
    puro, hetero = dominante * 2, dominante + dominante.lower()
    filhas = prole.genotipos.get(puro, Fraction(0))
    filhos = filhas + prole.genotipos.get(hetero, Fraction(0))
    total = (filhas + filhos) / 2
    return Resposta(
        materia="genetica", titulo="Herança influenciada pelo sexo",
        resultado=f"Filhas afetadas: {com_porcentagem(filhas)}; Filhos homens afetados: {com_porcentagem(filhos)}; Total de afetados: {com_porcentagem(total)}",
        formula="P(afetado) = [P(entre as filhas) + P(entre os filhos homens)] / 2",
        dados={"mãe": prole.pai1, "pai": prole.pai2},
        passos=[
            f"Gametas da mãe ({prole.pai1}): {', '.join(prole.gametas1)}",
            f"Gametas do pai ({prole.pai2}): {', '.join(prole.gametas2)}",
            f"Genótipos, iguais nos dois sexos: {listar(prole.genotipos)}",
            f"Mulheres só manifestam com {puro}: {filhas}",
            f"Homens manifestam com {puro} ou {hetero}: {filhos}",
            f"No total: ({filhas} + {filhos}) / 2 = {total}",
        ],
        explicacao=(
            f"O gene está em um cromossomo autossômico, mas os hormônios mudam a dominância: o alelo {dominante} é dominante nos homens e recessivo nas mulheres. "
            f"O exemplo clássico das provas é a calvície: o heterozigoto {hetero} é calvo se for homem e não calvo se for mulher. "
            "É diferente da herança ligada ao sexo, em que o gene fica no cromossomo X."
        ),
        valores={
            "gametas1": prole.gametas1, "gametas2": prole.gametas2, "quadro": prole.quadro,
            "genotipos": {g: str(f) for g, f in prole.genotipos.items()},
            "afetadas_entre_filhas": str(filhas), "afetados_entre_filhos": str(filhos), "afetados_total": str(total),
        },
    )
