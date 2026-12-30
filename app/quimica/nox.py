"""Número de oxidação pelas regras do ensino médio."""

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
EXCECOES = {"FeS2": {"Fe": 2, "S": -1}}  # pirita: o enxofre forma o íon S₂²⁻


def _sinal(x: Fraction) -> str:
    return f"+{x}" if x > 0 else str(x)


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
        if abs(valor) > 8 or valor > MAXIMOS.get(elemento, 8):
            raise ErroCalculo("As regras do ensino médio não resolvem essa fórmula. Confira a fórmula e a carga.")
        nox[elemento] = valor
        partes = [f"{atomos[e]}·({_sinal(v)})" for e, v in nox.items() if e != elemento]
        passos.append(f"{' + '.join([*partes, f'{atomos[elemento]}·x'])} = {carga}, então {elemento} = {_sinal(valor)}")

    if len(atomos) == 1:
        elemento = next(iter(atomos))
        nox[elemento] = Fraction(carga, atomos[elemento])
        passos.append("Substância simples: NOX zero" if carga == 0 else f"Íon de um só elemento: NOX = carga / número de átomos = {_sinal(nox[elemento])}")
    elif carga == 0 and texto in EXCECOES:
        for elemento, valor in EXCECOES[texto].items():
            fixar(elemento, valor, "caso especial da pirita")
    else:
        for e in atomos:
            if e in FIXOS:
                fixar(e, FIXOS[e], "NOX fixo")
        if "H" in atomos:
            hidreto = set(atomos) - {"H"} <= HIDRETOS
            fixar("H", -1 if hidreto else 1, "hidreto" if hidreto else "regra do hidrogênio")
        if "O" in atomos and "F" not in atomos:
            fixar("O", -2, "regra do oxigênio")
        if not {"O", "F"} & set(atomos):
            for e in ("Cl", "Br", "I"):
                if e in atomos:
                    fixar(e, -1, "halogênio sem oxigênio nem flúor")
            if "S" in atomos and not {"Cl", "Br", "I"} & set(atomos):
                fixar("S", -2, "sulfeto")
        faltam = [e for e in atomos if e not in nox]
        for anion, (e, valor) in ANIONS.items():
            if len(faltam) > 1 and anion in texto and e in faltam:
                fixar(e, valor, f"no ânion {anion}")
                faltam.remove(e)
        if len(faltam) > 1:
            raise ErroCalculo(f"Mais de um elemento tem NOX variável ({', '.join(faltam)}). As regras do ensino médio não resolvem essa fórmula.")
        if faltam:
            calcular(faltam[0])
        elif sum(atomos[e] * v for e, v in nox.items()) != carga:
            if "O" not in atomos or "F" in atomos:
                raise ErroCalculo("A soma dos NOX não bate com a carga. Confira a fórmula e a carga.")
            passos.append("A soma não bate com a carga: o oxigênio não está com NOX -2 (peróxido ou superóxido)")
            del nox["O"]
            calcular("O")
            if not -2 < nox["O"] < 0:
                raise ErroCalculo("A soma dos NOX não bate com a carga. Confira a fórmula e a carga.")
    ordenado = {e: nox[e] for e in atomos}
    media = any(v.denominator > 1 for v in nox.values())
    return Resposta(
        materia="quimica", titulo="Número de oxidação (NOX)",
        resultado=", ".join(f"{e} = {_sinal(v)}" for e, v in ordenado.items()),
        formula="Soma de (átomos × NOX) = carga da espécie", dados={"fórmula": texto, "carga": str(carga)}, passos=passos,
        explicacao="Em uma substância neutra, a soma dos NOX é zero; em um íon, é igual à carga."
        + (" O valor fracionário é uma média: há átomos do mesmo elemento com NOX diferentes." if media else "")
        + (" Se o elemento aparece em partes diferentes da fórmula, como o N em NH4NO3, o valor é a média." if not media and len(atomos) > 1 else ""),
        valores={e: str(v) for e, v in ordenado.items()},
    )
