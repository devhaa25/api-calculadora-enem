"""Gases em mistura, massa atômica, compostos iônicos, solubilidade, hidrólise e energia de ativação."""

from math import gcd, log10, sqrt
from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Lista, Numero, Resposta
from app.comum.validacao import exigir_positivos
from app.quimica.formula import indice

n = numero


def resolver_mistura_gasosa(quantidades: Lista, pressao: Numero) -> Resposta:
    exigir_positivos(**{"pressão total": pressao})
    if len(quantidades) < 2 or any(q < 1e-12 for q in quantidades):
        raise ErroCalculo("Informe ao menos dois gases, com quantidades maiores que zero.")
    total = sum(quantidades)
    parciais = [q / total * pressao for q in quantidades]
    return Resposta(
        materia="quimica", titulo="Mistura gasosa", resultado="; ".join(f"P{indice(i)} = {n(p)} atm" for i, p in enumerate(parciais, 1)),
        formula="x do gás = n do gás / n total; P do gás = x·P total",
        dados={"mols": "; ".join(map(n, quantidades)), "P total": f"{n(pressao)} atm"},
        passos=[
            f"Total de mols: {' + '.join(map(n, quantidades))} = {n(total)}",
            *(f"Gás {i}: x = {n(q)} / {n(total)} = {n(q / total)}; P = {n(q / total)}·{n(pressao)} = {n(p)} atm" for i, (q, p) in enumerate(zip(quantidades, parciais), 1)),
        ],
        explicacao="Pela lei de Dalton, cada gás exerce a pressão que teria se estivesse sozinho no recipiente, e a soma delas é a pressão total. A fração em mols (x) é igual à porcentagem em volume.",
        valores={"parciais": parciais, "fracoes": [q / total for q in quantidades]},
    )


def resolver_massa_atomica(massas: Lista, abundancias: Lista) -> Resposta:
    if len(massas) != len(abundancias):
        raise ErroCalculo("Informe uma abundância para cada isótopo, na mesma ordem.")
    if any(m < 1e-12 for m in massas) or any(a < 0 for a in abundancias):
        raise ErroCalculo("As massas devem ser maiores que zero, e as abundâncias não podem ser negativas.")
    if abs(sum(abundancias) - 100) > 0.1:
        raise ErroCalculo(f"As abundâncias devem somar 100%. A soma deu {n(sum(abundancias))}%.")
    media = sum(m * a for m, a in zip(massas, abundancias)) / sum(abundancias)
    return Resposta(
        materia="quimica", titulo="Massa atômica", resultado=f"Massa atômica = {n(media)} u",
        formula="Massa atômica = (A₁·%₁ + A₂·%₂ + …) / 100",
        dados={"massas dos isótopos": "; ".join(map(n, massas)), "abundâncias": "; ".join(f"{n(a)}%" for a in abundancias)},
        passos=[
            f"Massa atômica = ({' + '.join(f'{n(m)}·{n(a)}' for m, a in zip(massas, abundancias))}) / {n(sum(abundancias))} = {n(media)} u",
        ],
        explicacao="Isótopos são átomos do mesmo elemento com números de nêutrons diferentes. A massa atômica da tabela periódica é a média ponderada das massas deles: quanto mais comum o isótopo, mais ele pesa na conta.",
        valores={"massa_atomica": media},
    )


CATIONS = {
    "Na": ("Na", 1, "sódio"), "K": ("K", 1, "potássio"), "Ag": ("Ag", 1, "prata"), "NH4": ("NH4", 1, "amônio"),
    "Mg": ("Mg", 2, "magnésio"), "Ca": ("Ca", 2, "cálcio"), "Ba": ("Ba", 2, "bário"), "Zn": ("Zn", 2, "zinco"),
    "Fe2": ("Fe", 2, "ferro(II)"), "Cu2": ("Cu", 2, "cobre(II)"), "Pb2": ("Pb", 2, "chumbo(II)"),
    "Fe3": ("Fe", 3, "ferro(III)"), "Al": ("Al", 3, "alumínio"),
}
ANIONS = {
    "F": ("F", 1, "fluoreto"), "Cl": ("Cl", 1, "cloreto"), "Br": ("Br", 1, "brometo"), "I": ("I", 1, "iodeto"),
    "OH": ("OH", 1, "hidróxido"), "NO3": ("NO3", 1, "nitrato"), "HCO3": ("HCO3", 1, "bicarbonato"),
    "O": ("O", 2, "óxido"), "S": ("S", 2, "sulfeto"), "SO4": ("SO4", 2, "sulfato"), "CO3": ("CO3", 2, "carbonato"),
    "PO4": ("PO4", 3, "fosfato"),
}
CARGAS = ["", "", "²", "³"]


def _escrever_ion(ion: str, carga: int, sinal: str) -> str:
    return f"{indice(ion)}{CARGAS[carga]}{sinal}"


def _com_indice(ion: str, indice: int) -> str:
    if indice == 1:
        return ion
    # Íons com mais de um átomo vão entre parênteses: Ca(OH)2, mas CaCl2.
    composto = sum(letra.isupper() for letra in ion) > 1
    return f"({ion}){indice}" if composto else f"{ion}{indice}"


def resolver_formula_ionica(
    cation: Literal["Na", "K", "Ag", "NH4", "Mg", "Ca", "Ba", "Zn", "Fe2", "Cu2", "Pb2", "Fe3", "Al"],
    anion: Literal["F", "Cl", "Br", "I", "OH", "NO3", "HCO3", "O", "S", "SO4", "CO3", "PO4"],
) -> Resposta:
    (c, qc, nome_c), (a, qa, nome_a) = CATIONS[cation], ANIONS[anion]
    divisor = gcd(qc, qa)
    x, y = qa // divisor, qc // divisor
    formula = _com_indice(c, x) + _com_indice(a, y)
    nome = f"{nome_a} de {nome_c}"
    # O nome da IUPAC, quando o usual é outro.
    oficial = f"; Nome da IUPAC: hidrogenocarbonato de {nome_c}" if anion == "HCO3" else ""
    classe = "base" if anion == "OH" else "óxido" if anion == "O" else "sal"
    return Resposta(
        materia="quimica", titulo="Fórmula de um composto iônico", resultado=f"Fórmula: {formula}; Nome: {nome}{oficial}",
        formula="x·(carga do cátion) = y·(carga do ânion)",
        dados={"cátion": f"{c}{CARGAS[qc]}⁺ ({nome_c})", "ânion": f"{a}{CARGAS[qa]}⁻ ({nome_a})"},
        passos=[
            f"O composto é neutro: {x}·(+{qc}) + {y}·(-{qa}) = 0",
            f"São {x} de {c}{CARGAS[qc]}⁺ para {y} de {a}{CARGAS[qa]}⁻: a carga de um vira o índice do outro, simplificando se possível",
            f"Fórmula: {formula}. O índice 1 não é escrito",
            f"Nome, com o ânion primeiro: {nome}. É {'uma' if classe == 'base' else 'um'} {classe}",
        ],
        explicacao=(
            "Na ligação iônica, o metal perde elétrons e o não metal ganha, e os íons de cargas opostas se atraem. A conta garante apenas a neutralidade: "
            "alguns pares, como prata com hidróxido, não formam um composto estável."
        ),
        valores={
            "formula": formula, "nome": nome, "cations": x, "anions": y,
            "cation": _escrever_ion(c, qc, "⁺"), "anion": _escrever_ion(a, qa, "⁻"), "carga_cation": qc, "carga_anion": qa,
        },
    )


def resolver_solubilidade(coeficiente: Numero, agua: Numero, soluto: Numero) -> Resposta:
    """Coeficiente em gramas de soluto por 100 g de água."""
    exigir_positivos(**{"coeficiente": coeficiente, "massa de água": agua, "massa de soluto": soluto})
    maximo = coeficiente * agua / 100
    passos = [f"Máximo que se dissolve: {n(coeficiente)}·{n(agua)} / 100 = {n(maximo)} g"]
    if abs(soluto - maximo) <= 1e-9 * maximo:
        tipo, corpo, falta = "saturada", 0.0, 0.0
        passos.append("Foi colocado exatamente o máximo: a solução é saturada, sem corpo de fundo")
    elif soluto < maximo:
        tipo, corpo, falta = "insaturada", 0.0, maximo - soluto
        passos.append(f"{n(soluto)} g é menos que o máximo: a solução é insaturada e ainda dissolve {n(maximo)} - {n(soluto)} = {n(falta)} g")
    else:
        tipo, corpo, falta = "saturada com corpo de fundo", soluto - maximo, 0.0
        passos.append(f"{n(soluto)} g passa do máximo: ficam no fundo {n(soluto)} - {n(maximo)} = {n(corpo)} g")
    final = f"; Dissolvido = {n(maximo)} g; Corpo de fundo = {n(corpo)} g" if corpo else f"; Ainda dissolve {n(falta)} g" if falta else ""
    return Resposta(
        materia="quimica", titulo="Solubilidade", resultado=f"Solução {tipo}{final}", formula="Máximo dissolvido = S·(massa de água) / 100; Corpo de fundo = soluto - máximo dissolvido",
        dados={"S": f"{n(coeficiente)} g/100 g de água", "água": f"{n(agua)} g", "soluto": f"{n(soluto)} g"}, passos=passos,
        explicacao="O coeficiente de solubilidade depende da temperatura: é o que mostram as curvas de solubilidade. Uma solução supersaturada tem mais soluto dissolvido que o máximo, mas é instável: basta agitar para o excesso se depositar.",
        valores={"maximo": maximo, "corpo_de_fundo": corpo, "ainda_dissolve": falta},
    )


def resolver_hidrolise(
    origem: Literal["acido_fraco", "base_fraca"], constante: Annotated[float, Field(gt=0, le=1, allow_inf_nan=False)], molaridade: Numero
) -> Resposta:
    """Sal de ácido fraco com base forte (pH > 7) ou de base fraca com ácido forte (pH < 7)."""
    exigir_positivos(molaridade=molaridade)
    if not 1e-13 <= constante <= 1e-2:
        raise ErroCalculo("Para ácidos e bases fracos, a constante deve ficar entre 10^-13 e 10^-2.")
    if molaridade > 100:
        raise ErroCalculo("A concentração é alta demais para uma solução aquosa. Confira o valor.")
    acido = origem == "acido_fraco"
    ion, k = ("OH⁻", "Ka") if acido else ("H⁺", "Kb")
    kh = 1e-14 / constante
    x = 2 * kh * molaridade / (kh + sqrt(kh * kh + 4 * kh * molaridade))
    # Abaixo disso, os íons da própria água pesam na conta.
    if x < 3e-7:
        raise ErroCalculo("A solução é tão diluída que os íons da própria água passam a contar, e o pH fica perto de 7.")
    p = -log10(x)
    ph = 14 - p if acido else p
    passos = [
        f"O íon {'negativo' if acido else 'positivo'} do sal reage com a água e libera {ion}: a solução fica {'básica' if acido else 'ácida'}",
        f"Kh = Kw / {k} = 10^-14 / ({n(constante)}) = {n(kh)}",
        f"Kh = x² / (ℳ - x), com x = [{ion}]. Resolvendo com ℳ = {n(molaridade)}: x = {n(x)} mol/L",
        f"{'pOH' if acido else 'pH'} = -log ({n(x)}) = {n(p)}",
    ]
    if acido:
        passos.append(f"pH = 14 - {n(p)} = {n(ph)}")
    return Resposta(
        materia="quimica", titulo="Hidrólise de um sal", resultado=f"pH = {n(ph)}; Solução {'básica' if acido else 'ácida'}",
        formula=f"Kh = Kw / {k}; [{ion}] ≈ √(Kh·ℳ)", dados={k: n(constante), "ℳ": f"{n(molaridade)} mol/L"}, passos=passos,
        explicacao=(
            "Quem é forte define o meio: sal de base forte com ácido fraco, como o bicarbonato de sódio, deixa a água básica; "
            "de ácido forte com base fraca, como o cloreto de amônio, ácida. Se os dois são fortes, como no NaCl, o pH continua 7. Vale a 25 °C."
        ),
        valores={"ph": ph, "kh": kh, "ion": x},
    )


def resolver_energia_de_ativacao(
    reagentes: Numero, complexo: Numero, produtos: Numero, com_catalisador: Numero | None = None
) -> Resposta:
    """Lê o gráfico de energia: cada parâmetro é a altura de um patamar, em kJ."""
    maior = max(reagentes, produtos)
    if complexo <= maior:
        raise ErroCalculo("O complexo ativado fica no topo do gráfico: a energia dele deve ser maior que a dos reagentes e a dos produtos.")
    if com_catalisador is not None and not maior < com_catalisador < complexo:
        raise ErroCalculo("Com catalisador, o topo fica mais baixo que o original, mas ainda acima dos reagentes e dos produtos.")
    ea, inversa, dh = complexo - reagentes, complexo - produtos, produtos - reagentes
    tipo = "exotérmica" if dh < 0 else "endotérmica" if dh > 0 else "sem troca de calor"
    dados = {"reagentes": f"{n(reagentes)} kJ", "complexo ativado": f"{n(complexo)} kJ", "produtos": f"{n(produtos)} kJ"}
    passos = [
        f"Ea = complexo - reagentes = {n(complexo)} - {par(reagentes)} = {n(ea)} kJ",
        f"ΔH = produtos - reagentes = {n(produtos)} - {par(reagentes)} = {n(dh)} kJ: reação {tipo}",
        f"Na reação inversa: Ea = {n(complexo)} - {par(produtos)} = {n(inversa)} kJ",
    ]
    resultado, valores = f"Ea = {n(ea)} kJ; ΔH = {n(dh)} kJ ({tipo})", {"ea": ea, "ea_inversa": inversa, "dh": dh}
    if com_catalisador is not None:
        nova = com_catalisador - reagentes
        dados["com catalisador"] = f"{n(com_catalisador)} kJ"
        passos.append(f"Com catalisador: Ea = {n(com_catalisador)} - {par(reagentes)} = {n(nova)} kJ. O ΔH não muda")
        resultado += f"; Com catalisador: Ea = {n(nova)} kJ"
        valores["ea_catalisada"] = nova
    return Resposta(
        materia="quimica", titulo="Energia de ativação", resultado=resultado, formula="Ea = E complexo - E reagentes; ΔH = E produtos - E reagentes",
        dados=dados, passos=passos,
        explicacao="A energia de ativação é a barreira que os reagentes precisam vencer. Quanto menor ela é, mais rápida é a reação. O catalisador cria um caminho com barreira menor e não é consumido. Aumentar a temperatura não muda a barreira, mas faz mais moléculas passarem por ela.",
        valores=valores,
    )
