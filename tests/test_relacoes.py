import pytest

from app.comum.modelos import ErroCalculo
from app.comum.relacoes import resolver_relacao
from app.fisica.relacoes import RELACOES as FISICA
from app.matematica.relacoes import RELACOES as MATEMATICA
from app.quimica.relacoes import RELACOES as QUIMICA

RELACOES = {r.rota: r for r in MATEMATICA + FISICA + QUIMICA}

# Resultado do exemplo de cada relação, calculado à parte.
ESPERADOS = {
    "velocidade-media": 12.5, "quantidade-de-movimento": 30, "impulso": 10, "forca-elastica": 20,
    "gravitacao": 683.935546875, "densidade": 2700, "pressao": 20000, "pressao-hidrostatica": 50000,
    "empuxo": 200, "prensa-hidraulica": 5000, "calor-sensivel": 6000, "calor-latente": 4000, "dilatacao": 0.006,
    "gases": 3, "ondas": 0.5, "lei-de-coulomb": 0.6, "campo-eletrico": 900000, "potencial-eletrico": 180000,
    "energia-eletrica": 82.5, "forca-magnetica-carga": 0.04, "forca-magnetica-fio": 0.6, "campo-de-um-fio": 4e-5,
    "clapeyron": 1, "velocidade-media-reacao": 0.03, "eletrolise": 6.35, "coligativas": 1.04, "pressao-osmotica": 7.626,
    "titulacao": 0.1, "alavanca": 400, "conducao-de-calor": 6000, "inducao-eletromagnetica": 12, "transformador": 12,
    "teorema-de-tales": 15, "forca-centripeta": 8000, "energia-cinetica": 240000, "energia-potencial": 600,
    "energia-elastica": 1, "capacidade-termica": 50, "corrente-eletrica": 1.5, "resistividade": 0.68,
    "volume-molar": 0.25, "porcentagem-em-massa": 0.9, "partes-por-milhao": 1.5, "grau-de-polimerizacao": 2000,
}


@pytest.mark.parametrize("rota", RELACOES)
def test_exemplo_e_todas_as_incognitas(rota):
    rel = RELACOES[rota]
    completo = resolver_relacao(rel, **rel.exemplo).valores
    achada = next(v.nome for v in rel.variaveis if v.padrao is None and v.nome not in rel.exemplo)
    assert completo[achada] == pytest.approx(ESPERADOS[rota], rel=1e-9)
    for var in rel.variaveis:
        if var.padrao is None:
            dados = {k: v for k, v in completo.items() if k != var.nome}
            assert resolver_relacao(rel, **dados).valores == pytest.approx(completo, rel=1e-9)


def test_passos_isolam_a_incognita():
    r = resolver_relacao(RELACOES["lei-de-coulomb"], f=0.6, q1=2e-6, q2=3e-6)
    assert r.passos[1] == "Isolando d: d = √(k·q₁·q₂ / F)"
    assert r.resultado == "d = 0,3 m"
    r = resolver_relacao(RELACOES["calor-sensivel"], q=-100, m=10, c=1)
    assert r.passos[1:] == ["Isolando ΔT: ΔT = Q / (m·c)", "ΔT = (-100) / (10·1) = -10 °C"]


def test_porcentagem_em_massa_calcula_a_parte_pura():
    # Minério de 250 g com 80% de pureza.
    assert resolver_relacao(RELACOES["porcentagem-em-massa"], p=80, m=250).valores["m1"] == pytest.approx(200)


def test_angulo():
    fio = RELACOES["forca-magnetica-fio"]
    assert resolver_relacao(fio, b=0.5, i=4, l=0.3, angulo=30).valores["f"] == pytest.approx(0.3)
    assert resolver_relacao(fio, b=0.5, i=4, l=0.3, angulo=0).valores["f"] == 0


@pytest.mark.parametrize(
    "rota, dados",
    [
        ("pressao", {"f": 1}),
        ("pressao", {"f": 1, "a": 1, "p": 1}),
        ("pressao", {"f": 1, "a": 0}),
        ("pressao", {"f": -1, "a": 1}),
        ("calor-sensivel", {"q": 10, "m": 1, "dt": 0}),
        ("calor-sensivel", {"q": 10, "m": 1, "dt": -5}),
        ("forca-magnetica-fio", {"f": 1, "b": 1, "i": 1, "angulo": 0}),
        ("forca-magnetica-fio", {"b": 1, "i": 1, "l": 1, "angulo": 200}),
        ("lei-de-coulomb", {"q1": 1, "q2": 1, "d": 1e-200}),
    ],
)
def test_dados_invalidos(rota, dados):
    with pytest.raises(ErroCalculo):
        resolver_relacao(RELACOES[rota], **dados)
