from itertools import combinations

import pytest

from app.comum.modelos import ErroCalculo
from app.fisica.muv import resolver

MOVIMENTOS = [
    {"v0": 2, "v": 14, "a": 3, "t": 4, "d": 32},
    {"v0": 20, "v": -10, "a": -10, "t": 3, "d": 15},
    {"v0": 30, "v": 10, "a": -5, "t": 4, "d": 80},
]


@pytest.mark.parametrize("movimento", MOVIMENTOS)
@pytest.mark.parametrize("nomes", list(combinations(["v0", "v", "a", "t", "d"], 3)))
def test_qualquer_trio_recupera_o_movimento(movimento, nomes):
    solucoes = resolver(**{n: movimento[n] for n in nomes}).valores["solucoes"]
    assert any(s == pytest.approx(movimento) for s in solucoes)


def test_duas_solucoes():
    # Lançado para cima a 20 m/s, passa por 15 m na subida e na descida.
    r = resolver(v0=20, a=-10, d=15)
    assert [s["t"] for s in r.valores["solucoes"]] == pytest.approx([1, 3])
    assert r.resultado == "1ª solução: v = 10 m/s e t = 1 s; 2ª solução: v = -10 m/s e t = 3 s"


def test_volta_ao_ponto_de_partida():
    assert resolver(v0=10, a=-10, d=0).valores["solucoes"][0]["t"] == pytest.approx(2)


def test_conversao_de_kmh():
    r = resolver(v0=0, v=72, t=5, velocidade_em_kmh=True)
    assert r.valores["solucoes"][0]["a"] == pytest.approx(4)
    assert "v = 72 km/h ÷ 3,6 = 20 m/s" in r.passos


@pytest.mark.parametrize(
    "dados",
    [
        {"v0": 1, "a": 1},
        {"v0": 1, "v": 2, "a": 1, "t": 1},
        {"v0": 0, "a": 1, "t": -1},
        {"v0": 5, "v": 5, "a": 0},
        {"v0": 5, "v": -5, "d": 0},
        {"v0": 0, "a": 0, "d": 10},
        {"v0": 0, "v": 5, "t": 0},
        {"a": 2, "t": 0, "d": 0},
        {"v0": 10, "a": -10, "d": 100},
        {"v0": 10, "v": 0, "a": 5},
    ],
)
def test_dados_invalidos(dados):
    with pytest.raises(ErroCalculo):
        resolver(**dados)
