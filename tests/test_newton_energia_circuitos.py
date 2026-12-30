from itertools import combinations

import pytest

from app.comum.modelos import ErroCalculo
from app.fisica.circuitos import resolver_ohm, resolver_resistores
from app.fisica.energia import resolver_energia_mecanica, resolver_trabalho
from app.fisica.newton import resolver_bloco, resolver_segunda_lei


@pytest.mark.parametrize("nomes", list(combinations(["forca", "massa", "aceleracao"], 2)))
def test_segunda_lei(nomes):
    caso = {"forca": -20, "massa": 4, "aceleracao": -5}
    assert resolver_segunda_lei(**{n: caso[n] for n in nomes}).valores == pytest.approx(caso)


@pytest.mark.parametrize(
    "dados, aceleracao, atrito",
    [
        ({"massa": 2, "forca": 10}, 5, 0),
        ({"massa": 2, "forca": -10, "atrito": 0.2}, -3, 4),
        ({"massa": 2, "forca": 3, "atrito": 0.2}, 0, 3),  # atrito estático só equilibra a força
        ({"massa": 2, "forca": 4, "atrito": 0.2}, 0, 4),  # no limite do deslizamento
        ({"massa": 3, "angulo": 30}, -5, 0),
        ({"massa": 3, "angulo": 30, "forca": 30}, 5, 0),
        ({"massa": 3, "angulo": 30, "forca": 15}, 0, 0),
        ({"massa": 3, "angulo": 30, "atrito": 0.6}, 0, 15),
        ({"massa": 1, "angulo": 45, "atrito": 0.5}, -3.5355339, 3.5355339),
    ],
)
def test_bloco(dados, aceleracao, atrito):
    v = resolver_bloco(**dados).valores
    assert (v["aceleracao"], v["atrito"]) == pytest.approx((aceleracao, atrito))


@pytest.mark.parametrize("angulo, trabalho", [(0, 40), (90, 0), (180, -40), (60, 20)])
def test_trabalho(angulo, trabalho):
    assert resolver_trabalho(10, 4, angulo).valores["trabalho"] == pytest.approx(trabalho)


def test_energia_mecanica():
    assert resolver_energia_mecanica(2, 0, 20, h=0).valores["v"] == pytest.approx(20)
    assert resolver_energia_mecanica(2, 20, 0, v=0).valores["h"] == pytest.approx(20)
    assert resolver_energia_mecanica(2, 20, 0, h=20).valores["v"] == 0
    v = resolver_energia_mecanica(3, 4, 7, h=5).valores
    assert v["cinetica_final"] + v["potencial_final"] == pytest.approx(v["energia_mecanica"])
    with pytest.raises(ErroCalculo, match="altura máxima é 20 m"):
        resolver_energia_mecanica(2, 20, 0, h=21)


@pytest.mark.parametrize("nomes", list(combinations(["tensao", "resistencia", "corrente", "potencia"], 2)))
def test_ohm_com_qualquer_dupla(nomes):
    caso = {"tensao": 12, "resistencia": 4, "corrente": 3, "potencia": 36}
    assert resolver_ohm(**{n: caso[n] for n in nomes}).valores == pytest.approx({"U": 12, "R": 4, "i": 3, "P": 36})


@pytest.mark.parametrize("associacao, equivalente", [("serie", 12), ("paralelo", 1)])
def test_resistores(associacao, equivalente):
    v = resolver_resistores([2, 4, 6] if associacao == "serie" else [2, 3, 6], associacao, 12).valores
    assert v["equivalente"] == pytest.approx(equivalente)
    assert sum(r["potencia"] for r in v["resistores"]) == pytest.approx(v["potencia_total"])
    soma = sum(r["tensao" if associacao == "serie" else "corrente"] for r in v["resistores"])
    assert soma == pytest.approx(12)


@pytest.mark.parametrize(
    "calcular",
    [
        lambda: resolver_segunda_lei(forca=1),
        lambda: resolver_segunda_lei(forca=1, massa=0),
        lambda: resolver_segunda_lei(forca=1, aceleracao=0),
        lambda: resolver_segunda_lei(forca=1, aceleracao=-1),
        lambda: resolver_bloco(1, angulo=90),
        lambda: resolver_bloco(1, atrito=-0.1),
        lambda: resolver_bloco(1, g=0),
        lambda: resolver_trabalho(-1, 2),
        lambda: resolver_trabalho(1, 2, 200),
        lambda: resolver_trabalho(1, 2, 0, 0),
        lambda: resolver_energia_mecanica(1, 0, 0),
        lambda: resolver_energia_mecanica(1, 0, 0, v=1, h=1),
        lambda: resolver_energia_mecanica(1, -1, 0, h=0),
        lambda: resolver_ohm(tensao=1),
        lambda: resolver_ohm(tensao=1, corrente=0),
        lambda: resolver_resistores([1, 0], "paralelo"),
        lambda: resolver_resistores([], "serie"),
    ],
)
def test_dados_invalidos(calcular):
    with pytest.raises(ErroCalculo):
        calcular()
