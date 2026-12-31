"""Genética molecular: transcrição, tradução e regra de Chargaff."""

from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Numero, Resposta, Texto
from app.genetica.cruzamento import contar

# Código genético padrão, com as bases na ordem U, C, A, G; * indica parada.
_BASES = "UCAG"
_LETRAS = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
CODIGO = dict(zip((a + b + c for a in _BASES for b in _BASES for c in _BASES), _LETRAS, strict=True))
AMINOACIDOS = {
    "A": ("Ala", "alanina"), "R": ("Arg", "arginina"), "N": ("Asn", "asparagina"), "D": ("Asp", "ácido aspártico"),
    "C": ("Cis", "cisteína"), "E": ("Glu", "ácido glutâmico"), "Q": ("Gln", "glutamina"), "G": ("Gli", "glicina"),
    "H": ("His", "histidina"), "I": ("Ile", "isoleucina"), "L": ("Leu", "leucina"), "K": ("Lis", "lisina"),
    "M": ("Met", "metionina"), "F": ("Fen", "fenilalanina"), "P": ("Pro", "prolina"), "S": ("Ser", "serina"),
    "T": ("Tre", "treonina"), "W": ("Trp", "triptofano"), "Y": ("Tir", "tirosina"), "V": ("Val", "valina"),
}
DNA_PARA_DNA = str.maketrans("ATCG", "TAGC")
DNA_PARA_RNA = str.maketrans("ATCG", "UAGC")
RNA_PARA_RNA = str.maketrans("AUCG", "UAGC")


def _trincas(sequencia: str) -> list[str]:
    return [sequencia[i : i + 3] for i in range(0, len(sequencia), 3)]


def _escrever(sequencia: str) -> str:
    return "-".join(_trincas(sequencia))


def resolver_sintese(
    sequencia: Texto, fita: Literal["molde", "codificante", "rnam"] = "molde",
    inicio: Literal["primeira_base", "aug"] = "primeira_base",
) -> Resposta:
    limpa = "".join(sequencia.split()).replace("-", "").upper()
    acido, bases = ("RNA", "AUCG") if fita == "rnam" else ("DNA", "ATCG")
    if not limpa or set(limpa) - set(bases):
        raise ErroCalculo(f"Sequência de {acido} inválida: use só as letras {', '.join(bases)}.")
    if len(limpa) < 3:
        raise ErroCalculo("Informe ao menos 3 bases, que formam um códon.")

    if fita == "molde":
        rna, tipo = limpa.translate(DNA_PARA_RNA), "fita molde do DNA (3' → 5')"
        passos = [
            f"Fita molde do DNA: {_escrever(limpa)}",
            f"Fita complementar do DNA (A com T, C com G): {_escrever(limpa.translate(DNA_PARA_DNA))}",
            f"Transcrição da fita molde (A → U, T → A, C → G, G → C): RNAm {_escrever(rna)}",
        ]
    elif fita == "codificante":
        rna, tipo = limpa.replace("T", "U"), "fita codificante do DNA (5' → 3')"
        passos = [
            f"Fita codificante do DNA: {_escrever(limpa)}",
            f"Fita molde (A com T, C com G): {_escrever(limpa.translate(DNA_PARA_DNA))}",
            f"O RNAm é igual à fita codificante, com U no lugar de T: {_escrever(rna)}",
        ]
    else:
        rna, tipo = limpa, "RNAm (5' → 3')"
        passos = [f"RNAm: {_escrever(rna)}"]

    comeco = 0
    if inicio == "aug":
        comeco = rna.find("AUG")
        if comeco < 0:
            raise ErroCalculo("O RNAm não tem o códon de início AUG. Confira a fita ou leia a partir da primeira base.")
        passos.append(f"A leitura começa no primeiro AUG, na base {comeco + 1}")
    lidos: list[str] = []
    parada = None
    sobra = (len(rna) - comeco) % 3
    for codon in _trincas(rna[comeco : len(rna) - sobra]):
        if CODIGO[codon] == "*":
            parada = codon
            break
        lidos.append(codon)
    letras = [CODIGO[c] for c in lidos]
    siglas = [AMINOACIDOS[x][0] for x in letras]
    if lidos:
        passos += [
            "Tradução: " + "; ".join(f"{c} = {s}" for c, s in zip(lidos, siglas)),
            "Anticódons do RNAt (3' → 5'): " + ", ".join(c.translate(RNA_PARA_RNA) for c in lidos),
            "Siglas: " + ", ".join(f"{AMINOACIDOS[x][0]} é {AMINOACIDOS[x][1]}" for x in dict.fromkeys(letras)),
        ]
    if parada:
        passos.append(f"{parada} é códon de parada: não corresponde a aminoácido e encerra a tradução")
    elif sobra:
        passos.append(f"{'Sobra 1 base' if sobra == 1 else 'Sobram 2 bases'} no fim, sem formar um códon")
    if siglas:
        proteina = f"Proteína: {'-'.join(siglas)} ({contar(len(siglas), 'aminoácido')})"
    else:
        proteina = "Nenhum aminoácido, pois a leitura começa em um códon de parada"
    return Resposta(
        materia="genetica", titulo="Transcrição e tradução", resultado=f"RNAm: {_escrever(rna)}; {proteina}",
        formula="DNA → RNAm → Proteína; 3 bases = 1 códon = 1 aminoácido",
        dados={"sequência": _escrever(limpa), "tipo": tipo},
        passos=passos,
        explicacao=(
            "Na transcrição, a fita molde do DNA serve de modelo para o RNAm, que tem uracila (U) no lugar de timina (T). "
            "Na tradução, o ribossomo lê o RNAm de três em três bases, e cada RNAt traz o aminoácido do códon. "
            "O código genético é degenerado: códons diferentes podem indicar o mesmo aminoácido. "
            "Aqui não são considerados os íntrons, que nos eucariontes são retirados antes da tradução."
        ),
        valores={"rnam": rna, "codons": lidos, "aminoacidos": siglas, "codon_de_parada": parada},
    )


def resolver_chargaff(
    base: Literal["A", "T", "C", "G"], porcentagem: Numero, total: Annotated[int, Field(ge=2, le=10**11)] | None = None
) -> Resposta:
    """Porcentagens das bases em um DNA de fita dupla e, com o total de bases, as quantidades."""
    if not 0 <= porcentagem <= 50:
        raise ErroCalculo("Em um DNA de fita dupla, cada base representa de 0% a 50% do total.")
    if total is not None and total % 2:
        raise ErroCalculo("O total de bases das duas fitas deve ser par, pois elas formam pares.")
    par = {"A": "T", "T": "A", "C": "G", "G": "C"}[base]
    x, y = [b for b in "ATCG" if b not in (base, par)]
    outra = 50 - porcentagem
    porcentagens = {b: porcentagem if b in (base, par) else outra for b in "ATCG"}
    passos = [
        f"{base} pareia com {par}, então {par} = {base} = {numero(porcentagem)}%",
        f"Juntas, {base} e {par} somam 2·{numero(porcentagem)}% = {numero(2 * porcentagem)}%",
        f"Sobram para {x} e {y}: 100% - {numero(2 * porcentagem)}% = {numero(2 * outra)}%",
        f"{x} e {y} são iguais entre si: {numero(2 * outra)}% / 2 = {numero(outra)}% cada",
    ]
    resultado = f"A = T = {numero(porcentagens['A'])}%; C = G = {numero(porcentagens['C'])}%"
    dados = {base: f"{numero(porcentagem)}%"}
    valores = {"porcentagens": porcentagens}
    if total is not None:
        exatas = {b: total * v / 100 for b, v in porcentagens.items()}
        if any(abs(v - round(v)) > 1e-6 for v in exatas.values()):
            raise ErroCalculo("Com esse total, a porcentagem não dá um número inteiro de bases. Confira os valores.")
        quantidades = {b: round(v) for b, v in exatas.items()}
        at, cg = quantidades["A"], quantidades["C"]
        pontes = 2 * at + 3 * cg
        dados["total de bases"] = str(total)
        passos += [
            f"Em {total} bases: " + ", ".join(f"{b} = {v}" for b, v in quantidades.items()),
            f"Ligações de hidrogênio (2 em cada par A-T e 3 em cada par C-G): 2·{at} + 3·{cg} = {pontes}",
        ]
        resultado += f"; A = T = {contar(at, 'base')}; C = G = {contar(cg, 'base')}; {pontes} ligações de hidrogênio"
        valores |= {"quantidades": quantidades, "ligacoes_de_hidrogenio": pontes}
    return Resposta(
        materia="genetica", titulo="Regra de Chargaff", resultado=resultado, formula="A = T; C = G; A + T + C + G = 100%",
        dados=dados, passos=passos,
        explicacao=(
            "No DNA de fita dupla, adenina (A) pareia com timina (T), e citosina (C), com guanina (G). "
            "Por isso as quantidades são iguais em cada par. A regra não vale para o RNA nem para DNA de fita simples."
        ),
        valores=valores,
    )
