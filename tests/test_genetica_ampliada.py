import pytest

from app.comum.modelos import ErroCalculo
from app.genetica.interacoes import resolver_interacao, resolver_ligacao, resolver_mapa, resolver_variacao


@pytest.mark.parametrize(
    "g1, g2, tipo, fracoes",
    [
        ("Aa", "Aa", "incompleta", ["1/4", "1/2", "1/4"]),
        ("AA", "aa", "codominancia", ["1"]),
        ("Aa", "Aa", "letal_dominante", ["2/3", "1/3"]),
        ("Aa", "Aa", "letal_recessivo", ["1/3", "2/3"]),
        ("Aa", "aa", "letal_dominante", ["1/2", "1/2"]),
    ],
)
def test_variacoes(g1, g2, tipo, fracoes):
    assert list(resolver_variacao(g1, g2, tipo).valores["fenotipos"].values()) == fracoes


@pytest.mark.parametrize(
    "tipo, proporcao",
    [
        ("complementares", "9 : 7"),
        ("epistasia_recessiva", "9 : 3 : 4"),
        ("epistasia_dominante", "12 : 3 : 1"),
        ("duplicados", "15 : 1"),
        ("quantitativa", "1 : 4 : 6 : 4 : 1"),
    ],
)
def test_interacoes(tipo, proporcao):
    assert f"(proporção {proporcao})" in resolver_interacao("AaBb", "AaBb", tipo).resultado


def test_ligacao():
    v = resolver_ligacao("cis", taxa=20).valores
    assert v["gametas"] == {"AB": 40, "ab": 40, "Ab": 10, "aB": 10}
    v = resolver_ligacao("trans", parentais=80, recombinantes=20).valores
    assert v["gametas"] == {"Ab": 40, "aB": 40, "AB": 10, "ab": 10}


@pytest.mark.parametrize(
    "distancias, ordem, trechos",
    [((17, 5, 12), "ACB", [12, 5]), ((10, 5, 15), "ABC", [10, 5]), ((4, 10, 6), "BAC", [4, 6])],
)
def test_mapa(distancias, ordem, trechos):
    assert resolver_mapa(*distancias).valores == {"ordem": ordem, "distancias": trechos}


@pytest.mark.parametrize(
    "calcular",
    [
        lambda: resolver_variacao("AaBb", "AaBb", "incompleta"),
        lambda: resolver_variacao("AA", "Aa", "letal_dominante"),
        lambda: resolver_variacao("Aa", "aa", "letal_recessivo"),
        lambda: resolver_interacao("Aa", "Aa", "duplicados"),
        lambda: resolver_ligacao("cis"),
        lambda: resolver_ligacao("cis", taxa=60),
        lambda: resolver_ligacao("cis", taxa=10, parentais=1, recombinantes=1),
        lambda: resolver_ligacao("cis", parentais=0, recombinantes=0),
        lambda: resolver_mapa(1, 2, 10),
    ],
)
def test_dados_invalidos(calcular):
    with pytest.raises(ErroCalculo):
        calcular()
