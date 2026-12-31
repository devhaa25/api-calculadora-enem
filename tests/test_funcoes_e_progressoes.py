from itertools import combinations

import pytest

from app.comum.modelos import ErroCalculo
from app.matematica import primeiro_grau
from app.matematica.progressoes import resolver_pa, resolver_pg, resolver_soma


def test_primeiro_grau():
    r = primeiro_grau.resolver(-2, 8)
    assert r.valores == {"raiz": 4, "corte_y": 8, "crescente": False}
    assert r.resultado == "x = 4"
    with pytest.raises(ErroCalculo):
        primeiro_grau.resolver(0, 1)


@pytest.mark.parametrize("nomes", list(combinations(["a1", "an", "n", "razao"], 3)))
@pytest.mark.parametrize(
    "resolver, razao, pa_ou_pg, soma",
    [
        (resolver_pa, "r", {"a1": 2, "an": 29, "n": 10, "razao": 3}, 155),
        (resolver_pa, "r", {"a1": 0.1, "an": -0.5, "n": 4, "razao": -0.2}, -0.8),
        (resolver_pg, "q", {"a1": 3, "an": 48, "n": 5, "razao": 2}, 93),
        (resolver_pg, "q", {"a1": 3, "an": -24, "n": 4, "razao": -2}, -15),
        (resolver_pg, "q", {"a1": 8, "an": 1, "n": 4, "razao": 0.5}, 15),
    ],
)
def test_qualquer_trio_recupera_a_progressao(resolver, razao, pa_ou_pg, soma, nomes):
    entrada = {razao if n == "razao" else n: pa_ou_pg[n] for n in nomes}
    s = resolver(**entrada).valores["solucoes"][0]
    assert [s["a1"], s["an"], s["n"], s[razao], s["soma"]] == pytest.approx([*pa_ou_pg.values(), soma])


def test_pg_com_duas_razoes():
    r = resolver_pg(a1=2, an=18, n=3)
    assert [(s["q"], s["soma"]) for s in r.valores["solucoes"]] == [(3, 26), (-3, 14)]


def test_pg_soma_infinita_e_constante():
    assert resolver_pg(a1=1, q=0.5, n=3).valores["solucoes"][0]["soma_infinita"] == 2
    assert resolver_pg(a1=5, q=1, n=4).valores["solucoes"][0]["soma"] == 20


def test_pg_razao_irracional():
    assert resolver_pg(a1=1, an=2, n=3).valores["solucoes"][0]["q"] == pytest.approx(2**0.5)


@pytest.mark.parametrize(
    "resolver, dados",
    [
        (resolver_pa, {"a1": 1, "r": 2}),
        (resolver_pa, {"a1": 1, "an": 6, "r": 2}),
        (resolver_pa, {"a1": 1, "an": -5, "r": 2}),
        (resolver_pa, {"a1": 1, "an": 1, "r": 0}),
        (resolver_pa, {"a1": 1, "an": 1, "n": 1}),
        (resolver_pg, {"a1": 0, "q": 2, "n": 3}),
        (resolver_pg, {"a1": 1, "an": 5, "q": 2}),
        (resolver_pg, {"a1": 1, "an": -4, "q": 2}),
        (resolver_pg, {"a1": 1, "an": 1, "q": -1}),
        (resolver_pg, {"a1": 1, "an": -4, "n": 3}),
        (resolver_pg, {"a1": 1, "q": 1000, "n": 1000}),
        (resolver_pg, {"a1": 1, "q": 0.001, "n": 1000}),
        (resolver_pg, {"a1": 1, "q": 2, "n": 1001}),
    ],
)
def test_dados_invalidos(resolver, dados):
    with pytest.raises(ErroCalculo):
        resolver(**dados)


@pytest.mark.parametrize("dados", [
    {"tipo": "aritmetica", "a1": 2, "an": 29, "n": 10, "soma": 155},
    {"tipo": "aritmetica", "a1": 5, "an": -7, "n": 4, "soma": -4},
    {"tipo": "geometrica", "a1": 3, "razao": 2, "n": 5, "soma": 93},
    {"tipo": "geometrica", "a1": 8, "razao": -0.5, "n": 4, "soma": 5},
    {"tipo": "geometrica", "a1": 7, "razao": 1, "n": 6, "soma": 42},
])
def test_somatorio_acha_o_que_falta(dados):
    for falta in set(dados) - {"tipo", "razao"}:
        v = resolver_soma(**{k: x for k, x in dados.items() if k != falta}).valores
        assert v[falta] == pytest.approx(dados[falta])


@pytest.mark.parametrize("dados", [
    {"tipo": "aritmetica", "a1": 2, "n": 3},
    {"tipo": "aritmetica", "a1": 2, "an": -2, "soma": 0},
    {"tipo": "aritmetica", "a1": 2, "an": 5, "soma": 8},
    {"tipo": "geometrica", "a1": 2, "n": 3, "soma": 14},
    {"tipo": "geometrica", "razao": -1, "n": 2, "soma": 0},
    {"tipo": "geometrica", "a1": 2, "razao": 2, "soma": 13},
])
def test_somatorio_recusa(dados):
    with pytest.raises(ErroCalculo):
        resolver_soma(**dados)
