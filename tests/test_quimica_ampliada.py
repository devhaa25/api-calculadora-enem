import pytest

from app.comum.modelos import ErroCalculo
from app.quimica import nox
from app.quimica.balanceamento import balancear
from app.quimica.transformacoes import (
    resolver_equilibrio,
    resolver_lei_velocidade,
    resolver_meia_vida,
    resolver_mistura,
    resolver_pilha,
    resolver_termoquimica,
)


@pytest.mark.parametrize(
    "equacao, coeficientes",
    [
        ("KMnO4 + H2O2 + H2SO4 -> K2SO4 + MnSO4 + H2O + O2", [2, 5, 3, 1, 2, 8, 5]),
        ("H2O2 -> H2O + O2", [2, 2, 1]),
        ("K2Cr2O7 + H2O2 + H2SO4 -> K2SO4 + Cr2(SO4)3 + H2O + O2", [1, 3, 4, 1, 1, 7, 3]),
    ],
)
def test_balanceamento_com_agua_oxigenada(equacao, coeficientes):
    assert list(balancear(equacao).coeficientes.values()) == coeficientes


@pytest.mark.parametrize(
    "formula, carga, esperado",
    [
        ("H2O", 0, {"H": "1", "O": "-2"}),
        ("KMnO4", 0, {"K": "1", "Mn": "7", "O": "-2"}),
        ("Cr2O7", -2, {"Cr": "6", "O": "-2"}),
        ("NH4", 1, {"N": "-3", "H": "1"}),
        ("H2O2", 0, {"H": "1", "O": "-1"}),
        ("Na2O2", 0, {"Na": "1", "O": "-1"}),
        ("KO2", 0, {"K": "1", "O": "-1/2"}),
        ("OF2", 0, {"O": "2", "F": "-1"}),
        ("NaH", 0, {"Na": "1", "H": "-1"}),
        ("NaBH4", 0, {"Na": "1", "B": "3", "H": "-1"}),
        ("CuSO4", 0, {"Cu": "2", "S": "6", "O": "-2"}),
        ("Fe2(SO4)3", 0, {"Fe": "3", "S": "6", "O": "-2"}),
        ("Fe3O4", 0, {"Fe": "8/3", "O": "-2"}),
        ("FeS2", 0, {"Fe": "2", "S": "-1"}),
        ("CS2", 0, {"C": "4", "S": "-2"}),
        ("HClO4", 0, {"H": "1", "Cl": "7", "O": "-2"}),
        ("CCl4", 0, {"C": "4", "Cl": "-1"}),
        ("CH4", 0, {"C": "-4", "H": "1"}),
        ("O2", 0, {"O": "0"}),
        ("Fe", 3, {"Fe": "3"}),
    ],
)
def test_nox(formula, carga, esperado):
    assert nox.resolver(formula, carga).valores == esperado


def test_energia_e_equilibrio():
    assert resolver_termoquimica("CH4 + O2 -> CO2 + H2O", [-75, 0, -394, -286]).valores["delta_h"] == -891
    assert resolver_equilibrio("N2 + H2 -> NH3", [1, 2, 4]).valores["kc"] == 2
    v = resolver_lei_velocidade(0.5, [2, 3], [2, 1]).valores
    assert v == {"velocidade": 6, "ordem_global": 3}


def test_pilha_nao_depende_da_ordem():
    esperado = {"ddp": 1.1, "catodo": "Cu", "anodo": "Zn"}
    assert resolver_pilha("Zn", -0.76, "Cu", 0.34).valores == esperado
    assert resolver_pilha("Cu", 0.34, "Zn", -0.76).valores == esperado


@pytest.mark.parametrize("falta", ["inicial", "final", "tempo", "meia_vida"])
def test_meia_vida(falta):
    caso = {"inicial": 80, "final": 10, "tempo": 15, "meia_vida": 5}
    v = resolver_meia_vida(**{k: x for k, x in caso.items() if k != falta}).valores
    assert v == pytest.approx({**caso, "meias_vidas": 3})


def test_nox_da_calcopirita_avisa_que_ha_duas_convencoes():
    r = nox.resolver("CuFeS2")
    assert r.valores == {"Cu": "1", "Fe": "3", "S": "-2"}
    assert "Cu = +2 e Fe = +2" in r.explicacao


def test_mistura():
    assert resolver_mistura([0.5, 2], [200, 100]).valores == {"concentracao": 1, "volume": 300}


@pytest.mark.parametrize(
    "calcular",
    [
        lambda: nox.resolver("CuFeS2", 1),
        lambda: nox.resolver("SO5"),
        lambda: nox.resolver("NaCl", 1),
        lambda: nox.resolver("NaCl2"),
        lambda: resolver_termoquimica("H2 + O2 -> H2O", [0, 0]),
        lambda: resolver_equilibrio("N2 + H2 -> NH3", [1, 0, 4]),
        lambda: resolver_equilibrio("C3H8 + O2 -> CO2 + H2O", [1e-300, 1e-300, 1, 1]),
        lambda: resolver_lei_velocidade(1, [1, 2], [1]),
        lambda: resolver_pilha("Zn", 1, "Cu", 1),
        lambda: resolver_meia_vida(inicial=10, final=20, tempo=1),
        lambda: resolver_meia_vida(inicial=10, tempo=1e6, meia_vida=1),
        lambda: resolver_meia_vida(inicial=10),
        lambda: resolver_mistura([1], [1]),
        lambda: resolver_mistura([1, 2], [1, 0]),
    ],
)
def test_dados_invalidos(calcular):
    with pytest.raises(ErroCalculo):
        calcular()
