"""Divisão celular, mutações, PCR, teste de paternidade e aconselhamento genético."""

from fractions import Fraction
from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Lista, Resposta, Texto
from app.genetica.cruzamento import contar
from app.genetica.molecular import AMINOACIDOS, CODIGO

n = numero


def resolver_divisao(cromossomos: Annotated[int, Field(ge=2, le=1000)], tipo: Literal["mitose", "meiose"]) -> Resposta:
    if cromossomos % 2:
        raise ErroCalculo("O número 2n é par, porque os cromossomos formam pares de homólogos.")
    total, metade = cromossomos, cromossomos // 2
    passos = [
        f"Antes da duplicação (G1): {total} cromossomos e {total} moléculas de DNA",
        f"Depois da duplicação (G2): {total} cromossomos, agora com 2 cromátides cada, e {2 * total} moléculas de DNA",
    ]
    if tipo == "mitose":
        celulas, finais = 2, total
        passos += [
            f"Anáfase: as cromátides-irmãs se separam, e a célula fica por um momento com {2 * total} cromossomos",
            f"No fim: 2 células iguais à inicial, com {total} cromossomos e {total} moléculas de DNA cada",
        ]
        explicacao = "A mitose mantém o número de cromossomos (2n → 2n). Serve para o crescimento, a renovação dos tecidos e a reprodução assexuada."
    else:
        celulas, finais = 4, metade
        passos += [
            f"Fim da meiose I: os homólogos se separam; 2 células com {contar(metade, 'cromossomo duplicado', 'cromossomos duplicados')} e {total} moléculas de DNA cada",
            f"Fim da meiose II: as cromátides-irmãs se separam; 4 células com {contar(metade, 'cromossomo')} e {contar(metade, 'molécula')} de DNA cada",
            f"Combinações de cromossomos nos gametas, sem permutação: 2^{metade} = {n(2**metade)}",
        ]
        explicacao = "A meiose reduz o número de cromossomos à metade (2n → n) e forma os gametas. A fecundação restaura o 2n. A permutação e a separação ao acaso dos homólogos geram variabilidade. Se um par não se separa, surgem alterações como a trissomia do 21."
    return Resposta(
        materia="genetica", titulo=tipo.capitalize(), resultado=f"{celulas} células com {contar(finais, 'cromossomo')} cada",
        formula="Mitose: 2n → 2 células com 2n" if tipo == "mitose" else "Meiose: 2n → 4 células com n; n = 2n / 2", dados={"2n": str(total)}, passos=passos, explicacao=explicacao,
        valores={"celulas": celulas, "cromossomos": finais, "dna_apos_duplicacao": 2 * total},
    )


def _ler_rna(sequencia: str, nome: str) -> str:
    limpa = "".join(sequencia.split()).replace("-", "").upper().replace("T", "U")
    if len(limpa) < 3 or set(limpa) - set("AUCG"):
        raise ErroCalculo(f"Sequência {nome} inválida: escreva ao menos 3 bases, só com as letras A, U (ou T), C e G.")
    return limpa


def _traduzir(rna: str) -> list[str]:
    """Siglas dos aminoácidos até o códon de parada, que também entra na lista."""
    siglas = []
    for i in range(0, len(rna) - 2, 3):
        letra = CODIGO[rna[i : i + 3]]
        siglas.append("parada" if letra == "*" else AMINOACIDOS[letra][0])
        if letra == "*":
            break
    return siglas


def resolver_mutacao(original: Texto, mutada: Texto) -> Resposta:
    """Sequências do RNAm ou da fita codificante, lidas a partir da primeira base."""
    a, b = _ler_rna(original, "original"), _ler_rna(mutada, "mutada")
    if a == b:
        raise ErroCalculo("As duas sequências são iguais: não há mutação.")
    antes, depois = _traduzir(a), _traduzir(b)
    diferenca = len(b) - len(a)
    # Só importa o que o ribossomo lê: do primeiro códon até a parada ou até o último códon completo.
    lido = 3 * len(antes)
    mesma_leitura = a[:lido] == b[:lido] and len(antes) == len(depois)
    passos = [f"Proteína original: {'-'.join(antes)}", f"Proteína mutada: {'-'.join(depois)}"]
    if diferenca:
        nome = "Inserção" if diferenca > 0 else "Deleção"
        passos.insert(0, f"{nome} de {contar(abs(diferenca), 'base')}")
        if diferenca % 3:
            tipo = f"{nome} com mudança da fase de leitura"
            passos.append(f"{abs(diferenca)} não é múltiplo de 3: todos os códons depois desse ponto são lidos de outra forma")
        else:
            tipo = f"{nome} sem mudança da fase de leitura"
            passos.append(f"{abs(diferenca)} é múltiplo de 3: os códons seguintes continuam alinhados")
        # Sem mudar a fase, a parada original só anda junto com os códons que entraram ou saíram.
        esperado = len(antes) + (diferenca // 3 if diferenca % 3 == 0 else 0)
        if mesma_leitura:
            passos[-1] = "A mudança fica fora do trecho traduzido: a proteína não muda"
        elif depois[-1] == "parada" and (antes[-1] != "parada" or len(depois) < esperado):
            passos.append("Surgiu um códon de parada antes da hora: a proteína fica mais curta")
    else:
        trocas = [i for i in range(len(a)) if a[i] != b[i]]
        passos.insert(0, "Trocas de base: " + ", ".join(f"{a[i]} → {b[i]} na posição {i + 1}" for i in trocas[:10]) + (" e outras" if len(trocas) > 10 else ""))
        if antes == depois:
            tipo = "Mutação silenciosa"
            passos.append(
                "A troca fica fora do trecho traduzido: a proteína não muda" if mesma_leitura
                else "Os aminoácidos são os mesmos, porque o código genético é degenerado"
            )
        elif depois[-1] == "parada" and (antes[-1] != "parada" or len(depois) < len(antes)):
            tipo = "Mutação sem sentido"
            passos.append("Surgiu um códon de parada antes da hora: a proteína fica mais curta")
        elif "parada" in antes and len(depois) > len(antes) or "parada" in antes and "parada" not in depois:
            tipo = "Perda do códon de parada"
            passos.append("O códon de parada virou um aminoácido: a proteína fica mais longa")
        else:
            tipo = "Mutação de sentido trocado"
            passos.append("Troca de aminoácido: " + ", ".join(f"{x} → {y} na posição {i}" for i, (x, y) in enumerate(zip(antes, depois), 1) if x != y))
    return Resposta(
        materia="genetica", titulo="Mutação gênica", resultado=f"{tipo}; Original: {'-'.join(antes)}; Mutada: {'-'.join(depois)}",
        formula="3 bases = 1 códon = 1 aminoácido", dados={"original": a, "mutada": b}, passos=passos,
        explicacao=(
            "Mutação gênica é uma mudança na sequência de bases. Só passa aos filhos se ocorrer nas células que formam os gametas. "
            "Na anemia falciforme, a mudança de uma única base troca o ácido glutâmico por valina."
        ),
        valores={"tipo": tipo, "original": antes, "mutada": depois},
    )


def resolver_pcr(ciclos: Annotated[int, Field(ge=1, le=60)], iniciais: Annotated[int, Field(ge=1, le=10**9)] = 1) -> Resposta:
    total = iniciais * 2**ciclos
    return Resposta(
        materia="genetica", titulo="Cópias de DNA por PCR", resultado=f"N = {n(total)} moléculas de DNA", formula="N = N₀·2^n",
        dados={"N₀": str(iniciais), "ciclos (n)": str(ciclos)},
        passos=[
            f"Cada ciclo dobra o número de moléculas: depois do primeiro, {n(iniciais)}·2 = {n(2 * iniciais)}",
            f"N = {n(iniciais)}·2^{ciclos} = {n(total)}",
        ],
        explicacao=(
            "A PCR copia um trecho do DNA fora da célula. O aquecimento separa as fitas, os iniciadores marcam o trecho e a enzima DNA polimerase monta as fitas novas. "
            "Permite analisar amostras mínimas, em testes de vírus, de paternidade e em investigações. A conta supõe que todo ciclo dobra tudo."
        ),
        valores={"moleculas": total},
    )


def resolver_paternidade(mae: Lista, filho: Lista, suposto_pai: Lista) -> Resposta:
    """Cada lista traz o tamanho dos fragmentos (as bandas) de uma pessoa."""
    m, f, p = set(mae), set(filho), set(suposto_pai)

    def listar(bandas: set[float]) -> str:
        return "; ".join(map(n, sorted(bandas))) or "nenhuma"

    if not f & m:
        raise ErroCalculo("O filho não tem nenhuma banda em comum com a mãe. Confira os dados.")
    paternas = f - m
    ausentes = paternas - p
    passos = [
        f"Bandas do filho que vêm da mãe: {listar(f & m)}",
        f"As outras só podem vir do pai: {listar(paternas)}",
    ]
    if not paternas:
        resultado, situacao = "Resultado inconclusivo; Todas as bandas do filho existem na mãe", "inconclusivo"
        passos.append("Sem banda exclusivamente paterna, é preciso analisar outros trechos do DNA")
    elif ausentes:
        resultado, situacao = f"Paternidade excluída; {'Falta a banda' if len(ausentes) == 1 else 'Faltam as bandas'} {listar(ausentes).replace('; ', ' e ')} no suposto pai", "excluida"
        passos.append(f"O suposto pai não tem: {listar(ausentes)}")
    else:
        resultado, situacao = "Paternidade compatível; O suposto pai tem todas as bandas que vieram do pai", "compativel"
        passos.append("O suposto pai tem todas elas")
    return Resposta(
        materia="genetica", titulo="Teste de paternidade", resultado=resultado, formula="Bandas que vieram do pai = bandas do filho - bandas da mãe",
        dados={"mãe": listar(m), "filho": listar(f), "suposto pai": listar(p)}, passos=passos,
        explicacao=(
            "Metade do DNA nuclear vem da mãe e metade vem do pai, então toda banda do filho deve existir em um dos dois. "
            "Uma banda sem origem exclui a paternidade no exercício. Na prática, os laboratórios comparam muitos trechos e calculam a probabilidade."
        ),
        valores={"situacao": situacao, "paternas": sorted(paternas), "ausentes": sorted(ausentes)},
    )


# situação: (descrição, chance de ser Aa, chance de transmitir o alelo a, justificativa)
SITUACOES = {
    "afetado": ("afetado (aa)", None, Fraction(1), "é aa: sempre transmite a"),
    "portador": ("normal, com pai, mãe ou filho afetado", Fraction(1), Fraction(1, 2), "com certeza é Aa: transmite a em 1/2 das vezes"),
    "irmao_afetado": ("normal, com irmão afetado e pais normais", Fraction(2, 3), Fraction(1, 3), "os pais são Aa × Aa e, sendo normal, tem 2/3 de chance de ser Aa: transmite a com chance 2/3·1/2 = 1/3"),
    "sem_historico": ("normal, sem o alelo (AA)", Fraction(0), Fraction(0), "é AA: nunca transmite a"),
}
Situacao = Literal["afetado", "portador", "irmao_afetado", "sem_historico"]


def resolver_aconselhamento(mae: Situacao, pai: Situacao) -> Resposta:
    (dm, _, pm, jm), (dp, _, pp, jp) = SITUACOES[mae], SITUACOES[pai]
    afetado = pm * pp
    portador = pm * (1 - pp) + pp * (1 - pm)
    return Resposta(
        materia="genetica", titulo="Risco de doença recessiva",
        resultado=f"P(filho aa, afetado) = {afetado} = {n(100 * afetado)}%; P(filho Aa, portador) = {portador} = {n(100 * portador)}%", formula="P(aa) = P(mãe transmite a)·P(pai transmite a)",
        dados={"mãe": dm, "pai": dp},
        passos=[
            f"Mãe: {jm}", f"Pai: {jp}",
            f"P(aa) = {pm}·{pp} = {afetado} = {n(100 * afetado)}%",
            f"P(filho Aa) = {portador} = {n(100 * portador)}%",
        ],
        explicacao=(
            "Vale para doenças autossômicas recessivas, como a fenilcetonúria e a fibrose cística. O 2/3 aparece porque, entre os filhos normais de Aa × Aa (1 AA e 2 Aa), "
            "dois em cada três são portadores. A chance é a mesma em cada gravidez. Casamentos entre parentes aumentam o risco, porque os dois podem ter o mesmo alelo."
        ),
        valores={"afetado": float(afetado), "portador": float(portador), "normal": float(1 - afetado)},
    )
