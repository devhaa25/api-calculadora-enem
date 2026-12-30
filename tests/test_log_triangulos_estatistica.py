from itertools import combinations

import pytest

from app.comum.modelos import ErroCalculo
from app.matematica import estatistica
from app.matematica.exponencial_log import resolver_exponencial, resolver_logaritmo
from app.matematica.triangulos import resolver_cossenos, resolver_retangulo, resolver_senos


@pytest.mark.parametrize("a, base, x", [(125, 5, 3), (8, 0.5, -3), (0.001, 10, -3), (1, 7, 0), (4, 8, 2 / 3), (2, 10, 0.30103)])
def test_logaritmo(a, base, x):
    assert resolver_logaritmo(a, base).valores["logaritmo"] == pytest.approx(x, abs=1e-6)


@pytest.mark.parametrize("a, b, c, x", [(1, 2, 32, 5), (-2, 3, -18, 2), (1, 2, 3, 1.5849625), (100, 0.5, 25, 2)])
def test_exponencial(a, b, c, x):
    assert resolver_exponencial(a, b, c).valores["x"] == pytest.approx(x)


@pytest.mark.parametrize("nomes", list(combinations(["oposto", "adjacente", "hipotenusa", "angulo"], 2)))
def test_retangulo_com_qualquer_dupla(nomes):
    triangulo = {"oposto": 3, "adjacente": 4, "hipotenusa": 5, "angulo": 36.86989764584402}
    assert resolver_retangulo(**{n: triangulo[n] for n in nomes}).valores == pytest.approx(triangulo)


def test_cossenos_com_tres_lados():
    v = resolver_cossenos(3, 4, 5).valores
    assert v["angulos"] == pytest.approx((36.8699, 53.1301, 90), abs=1e-4)
    assert v["area"] == pytest.approx(6)
    assert v["tipo"] == "retângulo"
    assert resolver_cossenos(2, 3, 4).valores["tipo"] == "obtusângulo"


def test_senos():
    v = resolver_senos(6, 60, 60).valores
    assert v["lados"] == pytest.approx((6, 6, 6))
    assert v["area"] == pytest.approx(15.588457)


@pytest.mark.parametrize(
    "valores, mediana, modas",
    [([3, 1, 2], 2, []), ([1, 1, 2, 2, 3], 2, [1, 2]), ([5], 5, [5]), ([4, 4], 4, [4]), ([1, 1, 2, 2], 1.5, [])],
)
def test_mediana_e_moda(valores, mediana, modas):
    v = estatistica.resolver(valores).valores
    assert (v["mediana"], v["modas"]) == (mediana, modas)


def test_estatistica_exata_e_lista_longa():
    assert estatistica.resolver([0.1, 0.2, 0.3]).valores["media"] == 0.2
    assert "…" in estatistica.resolver(list(range(100))).passos[0]


@pytest.mark.parametrize(
    "calcular",
    [
        lambda: resolver_logaritmo(0, 10),
        lambda: resolver_logaritmo(5, 1),
        lambda: resolver_logaritmo(5, -2),
        lambda: resolver_exponencial(1, 2, -4),
        lambda: resolver_exponencial(0, 2, 4),
        lambda: resolver_exponencial(1e-300, 2, 1e12),
        lambda: resolver_retangulo(oposto=5, hipotenusa=5),
        lambda: resolver_retangulo(oposto=5, angulo=90),
        lambda: resolver_retangulo(oposto=5),
        lambda: resolver_retangulo(oposto=0, adjacente=1),
        lambda: resolver_cossenos(1, 2, 3),
        lambda: resolver_cossenos(1, 2),
        lambda: resolver_cossenos(1, 2, 2, 60),
        lambda: resolver_senos(1, 90, 90),
        lambda: estatistica.resolver([]),
    ],
)
def test_dados_invalidos(calcular):
    with pytest.raises(ErroCalculo):
        calcular()
