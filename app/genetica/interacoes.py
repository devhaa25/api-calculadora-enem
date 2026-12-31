"""Variações das leis de Mendel, interação gênica, ligação e mapa gênico."""

from fractions import Fraction
from math import lcm
from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.comum.validacao import exigir_positivos
from app.genetica.cruzamento import Prole, contar, cruzar, listar

Genotipo = Annotated[str, Field(min_length=1, max_length=20)]


def _agrupar(genotipos: dict[str, Fraction], nomear) -> dict[str, Fraction]:
    grupos: dict[str, Fraction] = {}
    for g, f in genotipos.items():
        grupos[nomear(g)] = grupos.get(nomear(g), Fraction(0)) + f
    return grupos


def _proporcao(fracoes: dict[str, Fraction]) -> str:
    mmc = lcm(*(f.denominator for f in fracoes.values()))
    return " : ".join(str(int(f * mmc)) for f in fracoes.values())


def _responder(titulo: str, formula: str, prole: Prole, fenotipos: dict[str, Fraction], extras: list[str], explicacao: str) -> Resposta:
    return Resposta(
        materia="genetica", titulo=titulo, resultado=f"Fenótipos: {listar(fenotipos)}; Proporção {_proporcao(fenotipos)}", formula=formula,
        dados={"indivíduo 1": prole.pai1, "indivíduo 2": prole.pai2},
        passos=[
            f"Gametas de {prole.pai1}: {', '.join(prole.gametas1)}",
            f"Gametas de {prole.pai2}: {', '.join(prole.gametas2)}",
            f"Genótipos: {listar(prole.genotipos)}",
            *extras,
            f"Fenótipos: {listar(fenotipos)}",
        ],
        explicacao=explicacao,
        valores={
            "gametas1": prole.gametas1, "gametas2": prole.gametas2, "quadro": prole.quadro,
            "genotipos": {g: str(f) for g, f in prole.genotipos.items()},
            "fenotipos": {g: str(f) for g, f in fenotipos.items()},
        },
    )


def _letal_recessivo(prole: Prole, sobreviventes: dict[str, Fraction], extras: list[str], maior: str, menor: str) -> Resposta:
    """Quem sobrevive tem ao menos um alelo dominante: os genótipos variam, mas o fenótipo é um só."""
    hetero = maior + menor
    resposta = _responder(
        "Alelo letal", "Proporção entre os sobreviventes = fração / total de sobreviventes", prole, {f"{maior}_": Fraction(1)}, extras,
        f"O homozigoto recessivo ({menor * 2}) não se desenvolve. Em {hetero} × {hetero}, entre os que nascem, 1/3 é {maior * 2} e 2/3 são {hetero}: todos têm o fenótipo dominante.",
    )
    resposta.resultado = f"Genótipos dos sobreviventes: {listar(sobreviventes)}; Proporção {_proporcao(sobreviventes)}; Todos têm o fenótipo dominante"
    resposta.passos[-1:] = [f"Genótipos dos sobreviventes: {listar(sobreviventes)}", f"Todos têm ao menos um {maior}: o fenótipo é o dominante ({maior}_)"]
    resposta.valores["sobreviventes"] = {g: str(f) for g, f in sobreviventes.items()}
    return resposta


def resolver_variacao(
    genotipo1: Genotipo, genotipo2: Genotipo, tipo: Literal["incompleta", "codominancia", "letal_dominante", "letal_recessivo"]
) -> Resposta:
    prole = cruzar(genotipo1, genotipo2)
    if len(prole.pai1) != 2:
        raise ErroCalculo("Use apenas um gene, como Aa × Aa.")
    extras: list[str] = []
    if tipo.startswith("letal"):
        dominante = tipo == "letal_dominante"
        morre = next((g for g in (prole.pai1, prole.pai2) if (g.isupper() if dominante else g.islower())), None)
        if morre:
            raise ErroCalculo(f"Com esse alelo letal, indivíduos {morre} não sobrevivem e não podem ser genitores.")
        vivos = {g: f for g, f in prole.genotipos.items() if not (g.isupper() if dominante else g.islower())}
        total = sum(vivos.values(), Fraction(0))
        fenotipos = {g: f / total for g, f in vivos.items()}
        if total < 1:
            extras.append(f"Não sobrevivem: {1 - total} da prole. As frações são recalculadas entre os sobreviventes: divide-se por {total}")
        maior, menor = prole.pai1[0].upper(), prole.pai1[0].lower()
        if not dominante:
            return _letal_recessivo(prole, fenotipos, extras, maior, menor)
        titulo = "Alelo letal"
        explicacao = f"O homozigoto dominante ({maior * 2}) não se desenvolve. Por isso, em {maior}{menor} × {maior}{menor}, nascem 2 heterozigotos para cada homozigoto recessivo, e não 3 : 1."
    else:
        l1, l2 = prole.pai1[0].upper(), prole.pai1[0].lower()
        meio = "intermediário" if tipo == "incompleta" else "com as duas características"
        nomes = {l1 * 2: f"{l1 * 2} (característica 1)", l1 + l2: f"{l1 + l2} ({meio})", l2 * 2: f"{l2 * 2} (característica 2)"}
        fenotipos = {nomes[g]: f for g, f in prole.genotipos.items()}
        if tipo == "incompleta":
            titulo = "Dominância incompleta"
            explicacao = "O heterozigoto tem fenótipo intermediário, como a flor maravilha rosa, filha de vermelha e branca. As proporções de fenótipos e genótipos são iguais."
        else:
            titulo = "Codominância"
            explicacao = "O heterozigoto expressa os dois alelos ao mesmo tempo, como no tipo sanguíneo AB. As proporções de fenótipos e genótipos são iguais."
    return _responder(titulo, "Cada genótipo tem um fenótipo próprio" if not tipo.startswith("letal") else "Proporção entre os sobreviventes = fração / total de sobreviventes", prole, fenotipos, extras, explicacao)


def resolver_aditivos(genotipo1: Genotipo, genotipo2: Genotipo) -> Resposta:
    """Cruzamento na herança quantitativa: agrupa a prole pelo número de alelos aditivos."""
    prole = cruzar(genotipo1, genotipo2)
    genes = len(prole.pai1) // 2
    contagem = _agrupar(prole.genotipos, lambda g: sum(c.isupper() for c in g))
    fenotipos = {f"com {contar(k, 'alelo aditivo', 'alelos aditivos')}": contagem[k] for k in sorted(contagem, reverse=True)}
    return _responder(
        "Herança quantitativa", f"Número máximo de fenótipos = 2·n + 1 = {2 * genes + 1}, com n = {contar(genes, 'par', 'pares')} de genes", prole, fenotipos, [],
        "Cada alelo aditivo, escrito com letra maiúscula, soma o mesmo efeito, como na cor da pele e na altura. O fenótipo depende só de quantos alelos aditivos há, não de quais.",
    )


def resolver_interacao(
    genotipo1: Genotipo, genotipo2: Genotipo,
    tipo: Literal["complementares", "epistasia_recessiva", "epistasia_dominante", "duplicados"],
) -> Resposta:
    # Na epistasia, o primeiro gene escrito é o que esconde o outro: em IiCc, o I.
    prole = cruzar(genotipo1, genotipo2, ordem_escrita=True)
    genes = len(prole.pai1) // 2
    if genes != 2:
        raise ErroCalculo("A interação gênica usa dois genes, como AaBb × AaBb.")
    a, b = prole.pai1[0].upper(), prole.pai1[2].upper()
    ra, rb = a.lower(), b.lower()

    def nomear(g: str) -> str:
        dom_a, dom_b = g[0].isupper(), g[2].isupper()
        if tipo == "complementares":
            return f"{a}_{b}_ (característica presente)" if dom_a and dom_b else "demais (característica ausente)"
        if tipo == "duplicados":
            return "com ao menos um dominante" if dom_a or dom_b else f"{ra * 2}{rb * 2}"
        if tipo == "epistasia_recessiva" and not dom_a:
            return f"{ra * 2}__ (epistático)"
        if tipo == "epistasia_dominante" and dom_a:
            return f"{a}___ (epistático)"
        return (f"{a}_" if dom_a else ra * 2) + (f"{b}_" if dom_b else rb * 2)

    titulo, explicacao = {
        "complementares": ("Genes complementares", "A característica só aparece quando há ao menos um dominante de cada gene. Entre dois duplo-heterozigotos, a proporção é 9 : 7."),
        "epistasia_recessiva": ("Epistasia recessiva", f"O par {ra * 2} esconde o efeito do gene {b}, como na pelagem de camundongos. Entre dois duplo-heterozigotos, a proporção é 9 : 3 : 4."),
        "epistasia_dominante": ("Epistasia dominante", f"Um só alelo {a} já esconde o efeito do gene {b}, como na cor dos frutos da abóbora. Entre dois duplo-heterozigotos, a proporção é 12 : 3 : 1."),
        "duplicados": ("Genes duplicados", "Basta um alelo dominante, de qualquer dos genes, para expressar a característica. Entre dois duplo-heterozigotos, a proporção é 15 : 1."),
    }[tipo]
    fenotipos = _agrupar(prole.genotipos, nomear)
    return _responder(titulo, "Dois genes atuam sobre uma só característica", prole, fenotipos, [], explicacao)


def resolver_ligacao(
    arranjo: Literal["cis", "trans"], taxa: Numero | None = None, parentais: Numero | None = None, recombinantes: Numero | None = None
) -> Resposta:
    """Gametas de um duplo-heterozigoto com genes ligados, pela taxa ou pela contagem de descendentes."""
    passos = []
    if taxa is not None and parentais is None and recombinantes is None:
        dados = {"taxa de recombinação": f"{numero(taxa)}%"}
    elif taxa is None and parentais is not None and recombinantes is not None:
        if parentais < 0 or recombinantes < 0 or parentais + recombinantes == 0:
            raise ErroCalculo("As contagens não podem ser negativas nem ambas iguais a zero.")
        total = parentais + recombinantes
        taxa = 100 * recombinantes / total
        dados = {"parentais": numero(parentais), "recombinantes": numero(recombinantes)}
        passos.append(f"Taxa = recombinantes / total = {numero(recombinantes)} / {numero(total)} = {numero(taxa)}%")
    else:
        raise ErroCalculo("Informe só a taxa de recombinação, ou só as contagens de parentais e recombinantes.")
    if not 0 <= taxa <= 50:
        raise ErroCalculo("A taxa de recombinação vai de 0% a 50%. Confira se parentais e recombinantes não estão trocados.")
    p, r = (100 - taxa) / 2, taxa / 2
    parental, recomb = (("AB", "ab"), ("Ab", "aB")) if arranjo == "cis" else (("Ab", "aB"), ("AB", "ab"))
    gametas = {**dict.fromkeys(parental, p), **dict.fromkeys(recomb, r)}
    genitor = "/".join(parental)
    return Resposta(
        materia="genetica", titulo="Ligação gênica e permutação",
        resultado=f"Distância = {numero(taxa)} UR; Parentais: {parental[0]} = {parental[1]} = {numero(p)}%; Recombinantes: {recomb[0]} = {recomb[1]} = {numero(r)}%",
        formula="Taxa = recombinantes / (parentais + recombinantes); 1% de recombinação = 1 UR (unidade de recombinação, ou centimorgan)",
        dados={"genitor": genitor, **dados},
        passos=[
            *passos,
            f"Gametas parentais ({', '.join(parental)}): (100% - {numero(taxa)}%) / 2 = {numero(p)}% cada",
            f"Gametas recombinantes ({', '.join(recomb)}): {numero(taxa)}% / 2 = {numero(r)}% cada",
            f"Distância entre os genes: {numero(taxa)} UR",
        ],
        explicacao="Genes no mesmo cromossomo tendem a ser herdados juntos e só se separam por permutação (crossing-over). Quanto mais distantes, maior a taxa. Com 50%, eles se comportam como genes independentes.",
        valores={"taxa": taxa, "gametas": gametas},
    )


def resolver_mapa(ab: Numero, bc: Numero, ac: Numero) -> Resposta:
    exigir_positivos(ab=ab, bc=bc, ac=ac)
    # O gene do meio é o que não participa da maior distância.
    maior, outra1, outra2, ordem = max(
        (ac, ab, bc, "ABC"), (ab, ac, bc, "ACB"), (bc, ab, ac, "BAC"), key=lambda item: item[0]
    )
    if abs(maior - outra1 - outra2) > 1e-6 * maior:
        raise ErroCalculo("As distâncias não formam um mapa: a maior deve ser igual à soma das outras duas.")
    distancia = {frozenset("AB"): ab, frozenset("BC"): bc, frozenset("AC"): ac}
    d1, d2 = distancia[frozenset(ordem[:2])], distancia[frozenset(ordem[1:])]
    mapa = f"{ordem[0]} ({numero(d1)} UR) {ordem[1]} ({numero(d2)} UR) {ordem[2]}"
    return Resposta(
        materia="genetica", titulo="Mapa gênico", resultado=f"Ordem dos genes: {'-'.join(ordem)}; Distância {ordem[0]}-{ordem[1]} = {numero(d1)} UR; Distância {ordem[1]}-{ordem[2]} = {numero(d2)} UR",
        formula="Maior distância = soma das outras duas",
        dados={"A-B": f"{numero(ab)} UR", "B-C": f"{numero(bc)} UR", "A-C": f"{numero(ac)} UR"},
        passos=[
            f"Maior distância: {numero(maior)} UR, entre {ordem[0]} e {ordem[2]}, que ficam nas pontas",
            f"O gene {ordem[1]} fica no meio: {numero(d1)} + {numero(d2)} = {numero(maior)}",
            f"Mapa: {mapa}",
        ],
        explicacao="A taxa de recombinação entre dois genes é usada como medida da distância entre eles no cromossomo. A ordem inversa representa o mesmo mapa.",
        valores={"ordem": ordem, "distancias": [d1, d2]},
    )
