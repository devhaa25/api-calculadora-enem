"""Herança ligada ao cromossomo X."""

import re
from collections import Counter
from fractions import Fraction
from typing import Literal

from app.comum.modelos import ErroCalculo, Resposta
from app.genetica.cruzamento import com_porcentagem, listar


def resolver(mae: str, pai: str, heranca: Literal["recessiva", "dominante"] = "recessiva") -> Resposta:
    """Genótipos como XAXa (mãe) e XAY (pai). A característica pode ser recessiva ou dominante."""
    m = re.fullmatch(r"X([A-Za-z])X([A-Za-z])", "".join(mae.split()))
    p = re.fullmatch(r"X([A-Za-z])Y", "".join(pai.split()))
    if not m or not p:
        raise ErroCalculo("Use genótipos como XAXa para a mãe e XAY para o pai.")
    alelos_mae = sorted(m.groups())
    alelo_pai = p.group(1)
    if len({a.upper() for a in (*alelos_mae, alelo_pai)}) != 1:
        raise ErroCalculo("A mãe e o pai devem usar a mesma letra para o gene.")

    genotipo_mae, genotipo_pai = "X{}X{}".format(*alelos_mae), f"X{alelo_pai}Y"
    # A mãe contribui com um de dois alelos, cada um com probabilidade 1/2.
    filhas = Counter("X{}X{}".format(*sorted((a, alelo_pai))) for a in alelos_mae)
    filhos = Counter(f"X{a}Y" for a in alelos_mae)

    def afetado(genotipo: str) -> bool:
        # As posições 1 e 3 guardam os alelos; no homem (XAY) só existe a 1.
        tem_dominante = any(alelo.isupper() for alelo in genotipo[1::2])
        return tem_dominante == (heranca == "dominante")

    def fracoes(contagem: Counter) -> dict[str, Fraction]:
        return {g: Fraction(n, 2) for g, n in sorted(contagem.items())}

    f_filhas, f_filhos = fracoes(filhas), fracoes(filhos)
    p_filhas = sum((f for g, f in f_filhas.items() if afetado(g)), Fraction(0))
    p_filhos = sum((f for g, f in f_filhos.items() if afetado(g)), Fraction(0))
    p_total = (p_filhas + p_filhos) / 2

    explicacao = (
        "O pai passa o X para todas as filhas e o Y para todos os filhos. "
        "Por isso, o alelo do X de um filho homem vem sempre da mãe."
    )
    if heranca == "recessiva":
        explicacao += " Homens têm um só X: basta um alelo recessivo para manifestar a característica, como na hemofilia e no daltonismo."
        if alelos_mae[0] != alelos_mae[1]:
            explicacao += " A mãe é portadora: tem o alelo, mas não manifesta a característica."
    return Resposta(
        materia="genetica",
        titulo="Herança ligada ao sexo",
        resultado=f"Filhas afetadas: {com_porcentagem(p_filhas)}; Filhos homens afetados: {com_porcentagem(p_filhos)}; Total de afetados: {com_porcentagem(p_total)}",
        formula="P(afetado) = [P(entre as filhas) + P(entre os filhos homens)] / 2",
        dados={"mãe": genotipo_mae, "pai": genotipo_pai, "herança": f"{heranca} ligada ao X"},
        passos=[
            f"Gametas da mãe ({genotipo_mae}): {', '.join(dict.fromkeys('X' + a for a in alelos_mae))}",
            f"Gametas do pai ({genotipo_pai}): X{alelo_pai}, Y",
            f"Entre as filhas: {listar(f_filhas)}; afetadas = {p_filhas}",
            f"Entre os filhos homens: {listar(f_filhos)}; afetados = {p_filhos}",
            f"No total: ({p_filhas} + {p_filhos}) / 2 = {p_total}",
        ],
        explicacao=explicacao,
        valores={
            "filhas": {g: str(f) for g, f in f_filhas.items()},
            "filhos": {g: str(f) for g, f in f_filhos.items()},
            "afetadas_entre_filhas": str(p_filhas),
            "afetados_entre_filhos": str(p_filhos),
            "afetados_total": str(p_total),
        },
    )
