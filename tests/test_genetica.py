import pytest

from app.comum.modelos import ErroCalculo
from app.genetica.cruzamento import resolver


@pytest.mark.parametrize(
    "g1, g2, genotipos",
    [
        ("Aa", "Aa", {"AA": "1/4", "Aa": "1/2", "aa": "1/4"}),
        ("AA", "aa", {"Aa": "1"}),
        ("aA", "aa", {"Aa": "1/2", "aa": "1/2"}),
    ],
)
def test_primeira_lei(g1, g2, genotipos):
    assert resolver(g1, g2).valores["genotipos"] == genotipos


def test_segunda_lei():
    r = resolver("AaBb", "BbAa")  # a ordem dos genes não importa
    assert r.valores["fenotipos"] == {"A_B_": "9/16", "A_bb": "3/16", "aaB_": "3/16", "aabb": "1/16"}
    assert "9 : 3 : 3 : 1" in r.resultado
    assert r.valores["genotipos"]["AaBb"] == "1/4"


@pytest.mark.parametrize(
    "g1, g2", [("", "Aa"), ("A", "Aa"), ("Ab", "Aa"), ("AaAa", "AaAa"), ("Aa", "Bb"), ("A1", "Aa"), ("AaBbCcDdEe",) * 2]
)
def test_genotipo_invalido(g1, g2):
    with pytest.raises(ErroCalculo):
        resolver(g1, g2)
