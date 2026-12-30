from itertools import combinations

import pytest

from app.comum.modelos import ErroCalculo
from app.quimica import estequiometria
from app.quimica.balanceamento import balancear, resolver
from app.quimica.solucoes import resolver_concentracao, resolver_diluicao, resolver_ph


@pytest.mark.parametrize(
    "equacao, coeficientes",
    [
        ("Fe + O2 -> Fe2O3", [4, 3, 2]),
        ("C3H8 + O2 = CO2 + H2O", [1, 5, 3, 4]),
        ("2H₂ + 7O₂ → H₂O", [2, 1, 2]),  # coeficientes escritos são ignorados
        ("Al + HCl -> AlCl3 + H2", [2, 6, 2, 3]),
        ("Ca(OH)2 + H3PO4 -> Ca3(PO4)2 + H2O", [3, 2, 1, 6]),
        ("KMnO4 + HCl -> KCl + MnCl2 + H2O + Cl2", [2, 16, 2, 2, 8, 5]),
        ("CuSO4.5H2O -> CuSO4 + H2O", [1, 1, 5]),
        ("C6H12O6 -> C2H5OH + CO2", [1, 2, 2]),
    ],
)
def test_balanceamento(equacao, coeficientes):
    assert list(balancear(equacao).coeficientes.values()) == coeficientes


def test_passos_do_balanceamento():
    passos = resolver("H2 + O2 -> H2O").passos
    assert "H: 2a = 2c" in passos
    assert "O: 2b = c" in passos


@pytest.mark.parametrize(
    "equacao",
    [
        "H2 + O2",
        "H2 -> O2",
        "H2 + -> H2O",
        "H2 + O2 -> H2O -> H2",
        "H2O -> H2O",
        "CO -> CO2",
        "CO + CO2 -> C3O4 + C2O3",
        "H2O2 + KMnO4 + H2SO4 -> K2SO4 + MnSO4 + H2O + O2",
        "Xx + O2 -> XxO",
    ],
)
def test_equacao_invalida(equacao):
    with pytest.raises(ErroCalculo):
        balancear(equacao)


AGUA = "H2 + O2 -> H2O"


def test_estequiometria_em_gramas_e_litros():
    v = estequiometria.resolver(AGUA, [("H2", 4.032, "g")], "H2O").valores
    assert (v["mol"], v["massa"]) == pytest.approx((2, 36.03))
    assert estequiometria.resolver(AGUA, [("O₂", 22.4, "L")], "H2O").valores["mol"] == pytest.approx(2)
    # Do produto para o reagente
    assert estequiometria.resolver(AGUA, [("H2O", 2, "mol")], "O2").valores["volume_cntp"] == pytest.approx(22.4)


def test_reagente_limitante_e_rendimento():
    v = estequiometria.resolver(AGUA, [("H2", 4, "mol"), ("O2", 1, "mol")], "H2O", rendimento=80).valores
    assert v["limitante"] == "O2"
    assert v["sobras_mol"] == pytest.approx({"H2": 2})
    assert v["mol"] == pytest.approx(1.6)
    assert estequiometria.resolver(AGUA, [("H2", 2, "mol"), ("O2", 1, "mol")], "H2O").valores["limitante"] is None


@pytest.mark.parametrize("nomes", list(combinations(["massa", "volume", "molaridade"], 2)))
def test_concentracao(nomes):
    caso = {"massa": 19.9985, "volume": 0.5, "molaridade": 1}
    v = resolver_concentracao("NaOH", **{n: caso[n] for n in nomes}).valores
    assert {n: v[n] for n in caso} == pytest.approx(caso)


@pytest.mark.parametrize("nomes", list(combinations(["c1", "v1", "c2", "v2"], 3)))
def test_diluicao(nomes):
    caso = {"c1": 2, "v1": 100, "c2": 0.5, "v2": 400}
    assert resolver_diluicao(**{n: caso[n] for n in nomes}).valores == pytest.approx({**caso, "solvente": 300})


@pytest.mark.parametrize("dado", [{"ph": 3}, {"poh": 11}, {"h": 1e-3}, {"oh": 1e-11}])
def test_ph(dado):
    v = resolver_ph(**dado).valores
    assert (v["ph"], v["poh"], v["meio"]) == (pytest.approx(3), pytest.approx(11), "ácido")
    assert (v["h"], v["oh"]) == (pytest.approx(1e-3), pytest.approx(1e-11, abs=0, rel=1e-6))


def test_ph_neutro_e_extremos():
    assert resolver_ph(h=1e-7).valores["meio"] == "neutro"
    assert resolver_ph(h=1).valores["ph"] == 0
    assert resolver_ph(oh=1).valores["meio"] == "básico"


@pytest.mark.parametrize(
    "calcular",
    [
        lambda: estequiometria.resolver(AGUA, [("N2", 1, "g")], "H2O"),
        lambda: estequiometria.resolver(AGUA, [("H2", 1, "g")], "H2"),
        lambda: estequiometria.resolver(AGUA, [("H2", 0, "g")], "H2O"),
        lambda: estequiometria.resolver(AGUA, [], "H2O"),
        lambda: estequiometria.resolver(AGUA, [("H2", 1, "g"), ("H2O", 1, "g")], "O2"),
        lambda: estequiometria.resolver(AGUA, [("H2", 1, "g")], "H2O", rendimento=120),
        lambda: estequiometria.resolver(AGUA, [("H2O", 1, "g")], "H2", rendimento=80),
        lambda: resolver_concentracao("NaOH", massa=1),
        lambda: resolver_concentracao("NaOH", massa=1, volume=0),
        lambda: resolver_diluicao(c1=1, v1=2),
        lambda: resolver_diluicao(c1=1, v1=100, v2=50),
        lambda: resolver_ph(),
        lambda: resolver_ph(ph=3, poh=11),
        lambda: resolver_ph(ph=15),
        lambda: resolver_ph(h=0),
    ],
)
def test_dados_invalidos(calcular):
    with pytest.raises(ErroCalculo):
        calcular()
