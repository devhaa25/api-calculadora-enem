import pytest

from app.comum.modelos import ErroCalculo
from app.quimica.formula import MASSAS, contar_atomos
from app.quimica.composicao import resolver_composicao


@pytest.mark.parametrize(
    "formula, atomos",
    [
        ("H2O", {"H": 2, "O": 1}),
        ("H₂O", {"H": 2, "O": 1}),
        ("CO", {"C": 1, "O": 1}),
        ("Co", {"Co": 1}),
        ("CH3COOH", {"C": 2, "H": 4, "O": 2}),
        ("Ca(OH)2", {"Ca": 1, "O": 2, "H": 2}),
        ("Al2(SO4)3", {"Al": 2, "S": 3, "O": 12}),
        ("Fe4(Fe(CN)6)3", {"Fe": 7, "C": 18, "N": 18}),
        ("CuSO4·5H2O", {"Cu": 1, "S": 1, "O": 9, "H": 10}),
    ],
)
def test_contar_atomos(formula, atomos):
    assert contar_atomos(formula) == atomos


@pytest.mark.parametrize(
    "formula, massa",
    [("H2O", 18.015), ("NaCl", 58.44), ("H2SO4", 98.07), ("C6H12O6", 180.156), ("CuSO4.5H2O", 249.68)],
)
def test_massa_molar(formula, massa):
    assert resolver_composicao(formula).valores["massa_molar"] == pytest.approx(massa, abs=0.02)


@pytest.mark.parametrize(
    "formula", ["", " ", "h2o", "Xx", "2H2O", "H0", "()2", "(OH", "OH)", "(2H)", "H2O.", "H-O", "H²"]
)
def test_formula_invalida(formula):
    with pytest.raises(ErroCalculo):
        contar_atomos(formula)


def test_tabela_periodica_completa():
    assert len(MASSAS) == 118
