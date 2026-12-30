import pytest

from app.comum.modelos import ErroCalculo
from app.matematica.segundo_grau import resolver


@pytest.mark.parametrize(
    "a, b, c, raizes",
    [
        (1, -5, 6, [3, 2]),
        (1, 5, 6, [-2, -3]),
        (-1, 0, 4, [-2, 2]),
        (1, 0, 0, [0]),
        (1, 3, 0, [0, -3]),
        (0.1, 0.2, 0.1, [-1]),  # em float, Δ não daria exatamente zero
        (1, 2, 5, []),
    ],
)
def test_raizes(a, b, c, raizes):
    assert resolver(a, b, c).valores["raizes"] == pytest.approx(raizes)


def test_vertice_e_passos():
    r = resolver(1, -5, 6)
    assert r.valores["vertice"] == [2.5, -0.25]
    assert r.resultado == "x₁ = 3 e x₂ = 2"
    assert "Δ = (-5)² - 4·1·6" in r.passos


def test_a_zero():
    with pytest.raises(ErroCalculo):
        resolver(0, 2, 1)
