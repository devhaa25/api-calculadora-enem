"""Herança dos sistemas ABO e Rh."""

from collections import Counter
from fractions import Fraction
from itertools import product

from app.comum.modelos import ErroCalculo, Resposta
from app.genetica.cruzamento import listar

# Chave: par de alelos em ordem alfabética, com O no lugar de i.
GENOTIPOS = {"AA": "IAIA", "AO": "IAi", "BB": "IBIB", "BO": "IBi", "AB": "IAIB", "OO": "ii"}
TIPOS = {"AA": "A", "AO": "A", "BB": "B", "BO": "B", "AB": "AB", "OO": "O"}
ALELOS = {"A": "IA", "B": "IB", "O": "i"}


def _ler_abo(texto: str) -> str:
    """Aceita IAi, Ai ou AO. Os tipos AB e O também servem, pois só têm um genótipo."""
    limpo = "".join(texto.split())
    if limpo.upper() in ("A", "B"):
        letra = limpo.upper()
        raise ErroCalculo(f"O tipo {letra} pode ter dois genótipos: informe {letra}{letra} ou {letra}i.")
    if limpo.upper() == "O":
        return "OO"
    if set(limpo) & set("ab"):
        raise ErroCalculo(f"Genótipo ABO inválido: '{texto}'. A e B são sempre maiúsculos, e só o i é minúsculo: AA, Ai, BB, Bi, AB ou ii.")
    # O 'I' maiúsculo é só o símbolo do gene; o 'i' minúsculo é o alelo recessivo.
    par = "".join(sorted(limpo.replace("I", "").replace("i", "O").upper()))
    if par not in GENOTIPOS:
        raise ErroCalculo(f"Genótipo ABO inválido: '{texto}'. Use AA, Ai, BB, Bi, AB ou ii.")
    return par


def _ler_rh(texto: str) -> str:
    par = "".join(sorted("".join(texto.split())))
    if par not in ("RR", "Rr", "rr"):
        raise ErroCalculo(f"Genótipo Rh inválido: '{texto}'. Use RR, Rr ou rr.")
    return par


def _cruzar(par1: str, par2: str) -> dict[str, Fraction]:
    contagem = Counter("".join(sorted(x + y)) for x, y in product(par1, par2))
    return {par: Fraction(n, 4) for par, n in sorted(contagem.items())}


def _agrupar(fracoes: dict[str, Fraction], nomear) -> dict[str, Fraction]:
    grupos: dict[str, Fraction] = {}
    for chave, fracao in fracoes.items():
        grupos[nomear(chave)] = grupos.get(nomear(chave), Fraction(0)) + fracao
    return grupos


def resolver(mae: str, pai: str, rh_mae: str | None = None, rh_pai: str | None = None) -> Resposta:
    if (rh_mae is None) != (rh_pai is None):
        raise ErroCalculo("Para calcular o fator Rh, informe o genótipo Rh da mãe e do pai.")
    abo_mae, abo_pai = _ler_abo(mae), _ler_abo(pai)
    genotipos = _cruzar(abo_mae, abo_pai)
    tipos = _agrupar(genotipos, TIPOS.get)

    def gametas(par: str) -> str:
        return ", ".join(ALELOS[a] for a in dict.fromkeys(par))

    dados = {"mãe": GENOTIPOS[abo_mae], "pai": GENOTIPOS[abo_pai]}
    passos = [
        f"Gametas da mãe ({GENOTIPOS[abo_mae]}): {gametas(abo_mae)}",
        f"Gametas do pai ({GENOTIPOS[abo_pai]}): {gametas(abo_pai)}",
        f"Genótipos dos filhos: {listar({GENOTIPOS[g]: f for g, f in genotipos.items()})}",
        f"Tipos sanguíneos: {listar(tipos)}",
    ]
    explicacao = "Os alelos IA e IB são codominantes entre si, e ambos são dominantes sobre i."
    valores = {
        "genotipos": {GENOTIPOS[g]: str(f) for g, f in genotipos.items()},
        "tipos": {t: str(f) for t, f in tipos.items()},
    }

    if rh_mae is not None:
        rh_m, rh_p = _ler_rh(rh_mae), _ler_rh(rh_pai)
        rh = _cruzar(rh_m, rh_p)
        fatores = _agrupar(rh, lambda par: "-" if par == "rr" else "+")
        tipos = {t + fator: f1 * f2 for t, f1 in tipos.items() for fator, f2 in fatores.items()}
        dados |= {"mãe": f"{dados['mãe']} {rh_m}", "pai": f"{dados['pai']} {rh_p}"}
        passos += [
            f"Fator Rh ({rh_m} × {rh_p}): {listar(rh)}",
            f"ABO e Rh são independentes, então as probabilidades se multiplicam: {listar(tipos)}",
        ]
        explicacao += " No fator Rh, R (positivo) domina r (negativo)."
        risco = rh_m == "rr" and "+" in fatores
        if risco:
            explicacao += (
                " Mãe Rh negativo com filho Rh positivo: há possibilidade de eritroblastose fetal, "
                "principalmente a partir da segunda gestação de filho Rh positivo."
            )
        valores |= {"rh": {g: str(f) for g, f in rh.items()}, "risco_eritroblastose": risco}
        valores["tipos"] = {t: str(f) for t, f in tipos.items()}

    return Resposta(
        materia="genetica",
        titulo="Sistemas ABO e Rh" if rh_mae is not None else "Sistema ABO",
        resultado=f"Tipos possíveis: {listar(tipos)}" + ("; Há possibilidade de eritroblastose fetal" if valores.get("risco_eritroblastose") else ""),
        formula="P = casos favoráveis / total de combinações dos gametas" + ("; P(ABO e Rh) = P(ABO)·P(Rh)" if rh_mae is not None else ""),
        dados=dados,
        passos=passos,
        explicacao=explicacao,
        valores=valores,
    )
