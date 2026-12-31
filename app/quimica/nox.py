"""Número de oxidação pelas regras do ensino médio."""

import re
from fractions import Fraction

from app.comum.modelos import ErroCalculo, Resposta, Texto
from app.quimica.formula import contar_atomos, normalizar

METAIS_1 = {"Li", "Na", "K", "Rb", "Cs", "Fr"}
METAIS_2 = {"Be", "Mg", "Ca", "Sr", "Ba", "Ra"}
FIXOS = {**dict.fromkeys(METAIS_1, 1), **dict.fromkeys(METAIS_2, 2), "Al": 3, "Zn": 2, "Ag": 1, "F": -1}
# Com estes elementos, o hidrogênio forma hidretos e tem NOX -1.
HIDRETOS = METAIS_1 | METAIS_2 | {"Al", "B"}
ANIONS = {"SO4": ("S", 6), "NO3": ("N", 5), "CO3": ("C", 4), "PO4": ("P", 5)}
MAXIMOS = {"C": 4, "N": 5, "P": 5, "S": 6, "Cl": 7, "Br": 7, "I": 7, "Cr": 6, "Mn": 7}
MINIMOS = {"C": -4, "N": -3, "P": -3, "S": -2}
EXCECOES = {
    "CuFeS2": ({"Cu": 1, "Fe": 3, "S": -2}, "caso especial da calcopirita"),
    "FeS2": ({"Fe": 2, "S": -1}, "caso especial da pirita"),  # o enxofre forma o íon S₂²⁻
    "FeCr2O4": ({"Fe": 2, "Cr": 3, "O": -2}, "caso especial da cromita, FeO·Cr2O3"),
}
# As regras só dizem que Cu + Fe = +4: outra divisão, que alguns materiais usam, também fecha a conta.
OBSERVACOES = {"CuFeS2": " Alguns materiais usam Cu = +2 e Fe = +2: a soma também dá zero, e o S continua com -2. Siga o que o seu livro ou a sua prova indicar."}
HALOGENIOS = ("Cl", "Br", "I")
OXIANIONS = (("O4", 7), ("O3", 5), ("O2", 3), ("O", 1))  # ClO4⁻, ClO3⁻, ClO2⁻ e ClO⁻
# Com ligação O-O e mais oxigênio do que o elemento central explica: ele fica no máximo, e o do oxigênio é uma média.
PEROXIDOS_COM_OXIDO = {"S2O8": ("S", 6, Fraction(-7, 4)), "SO5": ("S", 6, Fraction(-8, 5)), "CrO5": ("Cr", 6, Fraction(-6, 5))}
# NOX médio do oxigênio em peróxidos, superóxidos e ozonetos.
OXIGENIO_COM_O_O = {Fraction(-1), Fraction(-1, 2), Fraction(-1, 3)}
NAO_BATE = "A soma dos NOX não bate com a carga. Se for um íon, informe a carga: OH e -1. Se não for, confira a fórmula."


def _sinal(x: Fraction) -> str:
    return f"+{x}" if x > 0 else str(x)


def _separar_nitrogenio(atomos: dict[str, int], texto: str) -> dict[str, int]:
    """No NH4NO3, o N do cátion e o do ânion têm NOX diferentes: cada um vira um item, para não sair só a média."""
    no_amonio = sum(int(x or 1) for x in re.findall(r"\(NH4\)([0-9]*)", texto)) + len(re.findall(r"(?<!\()NH4", texto))
    if not 0 < no_amonio < atomos["N"]:
        return atomos
    anion = next((a for a in ("NO3", "NO2") if a in texto), "ânion")
    separados = {}
    for e, q in atomos.items():
        separados |= {"N do NH4": no_amonio, f"N do {anion}": q - no_amonio} if e == "N" else {e: q}
    return separados


def resolver(formula: Texto, carga: int = 0) -> Resposta:
    atomos = contar_atomos(formula)
    texto = normalizar(formula)
    if abs(carga) > 10:
        raise ErroCalculo("A carga do íon deve ficar entre -10 e +10.")
    nox: dict[str, Fraction] = {}
    passos = []

    def fixar(elemento: str, valor: int, motivo: str) -> None:
        nox[elemento] = Fraction(valor)
        passos.append(f"{elemento} = {_sinal(nox[elemento])} ({motivo})")

    def calcular(elemento: str) -> None:
        soma = sum(atomos[e] * v for e, v in nox.items() if e != elemento)
        valor = Fraction(carga - soma, atomos[elemento])
        simbolo = elemento.split()[0]
        if not MINIMOS.get(simbolo, -8) <= valor <= MAXIMOS.get(simbolo, 8):
            raise ErroCalculo("As regras do ensino médio não resolvem essa fórmula. Se for um íon, informe a carga: MnO4 e -1. Se não for, confira a fórmula.")
        nox[elemento] = valor
        partes = [f"{atomos[e]}·({_sinal(v)})" for e, v in nox.items() if e != elemento]
        passos.append(f"{' + '.join([*partes, f'{atomos[elemento]}·x'])} = {carga}, então {elemento} = {_sinal(valor)}")

    if len(atomos) == 1:
        elemento = next(iter(atomos))
        nox[elemento] = Fraction(carga, atomos[elemento])
        passos.append("Substância simples: NOX zero" if carga == 0 else f"Íon de um só elemento: NOX = carga / número de átomos = {_sinal(nox[elemento])}")
    elif carga == 0 and texto in EXCECOES:
        valores, motivo = EXCECOES[texto]
        for elemento, valor in valores.items():
            fixar(elemento, valor, motivo)
    else:
        amonio = "NH4" in texto and len(atomos) > 2
        if amonio:
            atomos = _separar_nitrogenio(atomos, texto)
        for e in atomos:
            if e in FIXOS:
                fixar(e, FIXOS[e], "NOX fixo")
        if "H" in atomos:
            hidreto = set(atomos) - {"H"} <= HIDRETOS
            fixar("H", -1 if hidreto else 1, "hidreto" if hidreto else "regra do hidrogênio")
        if "O" in atomos and "F" not in atomos:
            fixar("O", -2, "regra do oxigênio")
        if not {"O", "F"} & set(atomos):
            presentes = [e for e in HALOGENIOS if e in atomos]
            # Só entre halogênios, como no ICl, o mais eletronegativo é que fica com -1.
            for e in presentes[:1] if len(presentes) == len(atomos) else presentes:
                fixar(e, -1, "halogênio sem oxigênio nem flúor" if len(presentes) < len(atomos) else "o halogênio mais eletronegativo")
            if "S" in atomos and not presentes:
                fixar("S", -2, "sulfeto")
        if amonio:
            fixar("N do NH4" if "N do NH4" in atomos else "N", -3, "no íon NH4⁺")
        elif "CN" in texto and "N" in atomos:
            fixar("N", -3, "no grupo CN")
        faltam = [e for e in atomos if e not in nox]
        for anion, (e, valor) in ANIONS.items():
            if len(faltam) > 1 and anion in texto and e in faltam:
                fixar(e, valor, f"no ânion {anion}")
                faltam.remove(e)
        for grupo, (e, valor, _) in PEROXIDOS_COM_OXIDO.items():
            if grupo in texto and e in faltam:
                fixar(e, valor, "NOX máximo; há ligação O-O, como nos peróxidos")
                faltam.remove(e)
        if len(faltam) > 1 and "C" in faltam and "CN" in texto:
            fixar("C", 4 if "SCN" in texto else 2, "no íon " + ("SCN⁻" if "SCN" in texto else "CN⁻"))
            faltam.remove("C")
        for e in HALOGENIOS:
            if len(faltam) > 1 and e in faltam:
                # Fe(ClO4)2 tem o ânion ClO4⁻; em SOCl2 e COCl2, o cloro não está ligado ao oxigênio.
                resto = next((x for x in OXIANIONS if "C" not in atomos and re.search(rf"{e}{x[0]}(?![0-9])", texto)), None)
                fixar(e, resto[1] if resto else -1, f"no ânion {e}{resto[0]}" if resto else "halogênio que não está ligado ao oxigênio")
                faltam.remove(e)
        if len(faltam) > 1:
            raise ErroCalculo(f"Mais de um elemento tem NOX variável ({', '.join(faltam)}). As regras do ensino médio não resolvem essa fórmula.")
        if faltam:
            calcular(faltam[0])
            if texto == "CN" and nox["C"] != 2:
                raise ErroCalculo(NAO_BATE)
        elif sum(atomos[e] * v for e, v in nox.items()) != carga:
            if "O" not in atomos or "F" in atomos:
                raise ErroCalculo(NAO_BATE)
            passos.append("A soma não bate com a carga: o oxigênio não está com NOX -2 (há ligação O-O, como nos peróxidos)")
            del nox["O"]
            calcular("O")
            aceitos = {media for g, (_, _, media) in PEROXIDOS_COM_OXIDO.items() if g in texto} or OXIGENIO_COM_O_O
            if atomos["O"] < 2 or nox["O"] not in aceitos:
                raise ErroCalculo(NAO_BATE)
    ordenado = {e: nox[e] for e in atomos}
    media = any(v.denominator > 1 for v in nox.values())
    return Resposta(
        materia="quimica", titulo="Número de oxidação (NOX)",
        resultado="; ".join(f"{e} = {_sinal(v)}" for e, v in ordenado.items()),
        formula="Soma de (átomos × NOX) = carga da espécie", dados={"fórmula": texto, "carga": str(carga)}, passos=passos,
        explicacao="Em uma substância neutra, a soma dos NOX é zero; em um íon, é igual à carga."
        + (" O valor fracionário é uma média: há átomos do mesmo elemento com NOX diferentes." if media else "")
        + (" Se o elemento aparece em partes diferentes da fórmula, como o C em CH3COOH, o valor é a média." if not media and len(atomos) > 1 else "")
        + (OBSERVACOES.get(texto, "") if carga == 0 else ""),
        valores={e: str(v) for e, v in ordenado.items()},
    )
