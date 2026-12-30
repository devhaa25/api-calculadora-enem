from math import pi

import pytest
from fastapi.testclient import TestClient

from app.comum.modelos import ErroCalculo
from app.comum.relacoes import resolver_relacao
from app.fisica.circuitos import resolver_capacitor, resolver_gerador
from app.fisica.movimentos import resolver_encontro
from app.fisica.oscilacoes import resolver_mhs, resolver_nivel_sonoro
from app.fisica.relacoes import RELACOES as TODAS
from app.main import app

cliente = TestClient(app, raise_server_exceptions=False)
NOVAS = ("alavanca", "conducao-de-calor", "inducao-eletromagnetica", "transformador")
RELACOES = {r.rota: r for r in TODAS if r.rota in NOVAS}
# Resultado do exemplo de cada relação, calculado à parte.
ESPERADOS = {"alavanca": 400, "conducao-de-calor": 6000, "inducao-eletromagnetica": 12, "transformador": 12}


@pytest.mark.parametrize("rota", RELACOES)
def test_relacao_em_todas_as_incognitas(rota):
    rel = RELACOES[rota]
    completo = resolver_relacao(rel, **rel.exemplo).valores
    assert completo[rel.variaveis[0].nome] == pytest.approx(ESPERADOS[rota])
    for var in rel.variaveis:
        if var.padrao is None:
            dados = {k: v for k, v in completo.items() if k != var.nome}
            assert resolver_relacao(rel, **dados).valores == pytest.approx(completo)


def test_inducao_com_uma_espira():
    assert resolver_relacao(RELACOES["inducao-eletromagnetica"], fluxo=0.6, t=0.2).valores["fem"] == pytest.approx(3)


@pytest.mark.parametrize("dados", [{"f1": 10, "d1": 2}, {"f1": 10, "d1": 2, "d2": 0}, {"f1": -10, "d1": 2, "d2": 1}])
def test_alavanca_invalida(dados):
    with pytest.raises(ErroCalculo):
        resolver_relacao(RELACOES["alavanca"], **dados)


@pytest.mark.parametrize(
    "dados, tempo, posicao",
    [
        ({"v1": 80, "s2": 300, "v2": -70, "unidades": "km"}, 2, 160),  # sentidos opostos
        ({"v1": 20, "s2": 100, "v2": 15}, 20, 400),  # perseguição
        ({"s1": 50, "v1": -5, "s2": 0, "v2": 0}, 10, 0),  # um dos móveis parado
    ],
)
def test_encontro(dados, tempo, posicao):
    r = resolver_encontro(**dados)
    assert r.valores == pytest.approx({"tempo": tempo, "posicao": posicao})
    assert (" h;" in r.resultado) == (dados.get("unidades") == "km")


@pytest.mark.parametrize(
    "dados",
    [{"v1": 10, "s2": 100, "v2": 10}, {"v1": 10, "s2": 100, "v2": 20}, {"v1": 10, "s2": 0, "v2": 5}],
)
def test_encontro_impossivel(dados):
    with pytest.raises(ErroCalculo):
        resolver_encontro(**dados)


@pytest.mark.parametrize(
    "dados, esperado",
    [
        ({"sistema": "pendulo", "comprimento": 2.5}, {"periodo": pi, "frequencia": 1 / pi}),
        ({"sistema": "pendulo", "periodo": pi}, {"comprimento": 2.5}),
        ({"sistema": "mola", "massa": 2, "constante": 200}, {"periodo": pi / 5}),
        ({"sistema": "mola", "massa": 2, "periodo": pi / 5}, {"constante": 200}),
        ({"sistema": "mola", "constante": 200, "periodo": pi / 5}, {"massa": 2}),
    ],
)
def test_oscilacoes(dados, esperado):
    valores = resolver_mhs(**dados).valores
    assert {k: valores[k] for k in esperado} == pytest.approx(esperado)


@pytest.mark.parametrize(
    "dados",
    [
        {"sistema": "pendulo"},
        {"sistema": "pendulo", "comprimento": 1, "periodo": 2},
        {"sistema": "pendulo", "comprimento": 1, "g": 0},
        {"sistema": "mola", "massa": 1},
        {"sistema": "mola", "massa": 1, "constante": 0},
        {"sistema": "mola", "massa": 1, "constante": 1, "periodo": 1},
    ],
)
def test_oscilacoes_invalidas(dados):
    with pytest.raises(ErroCalculo):
        resolver_mhs(**dados)


@pytest.mark.parametrize("intensidade, nivel", [(1e-12, 0), (1e-5, 70), (1, 120)])
def test_nivel_sonoro(intensidade, nivel):
    assert resolver_nivel_sonoro(intensidade=intensidade).valores["nivel"] == pytest.approx(nivel)
    assert resolver_nivel_sonoro(nivel=nivel).valores["intensidade"] == pytest.approx(intensidade)


@pytest.mark.parametrize("dados", [{}, {"intensidade": 1, "nivel": 1}, {"intensidade": 0}, {"nivel": -1}, {"nivel": 1e12}])
def test_nivel_sonoro_invalido(dados):
    with pytest.raises(ErroCalculo):
        resolver_nivel_sonoro(**dados)


@pytest.mark.parametrize("dado", [{"resistencia_externa": 5}, {"corrente": 2}, {"tensao": 10}])
def test_gerador(dado):
    v = resolver_gerador(12, 1, **dado).valores
    assert v == pytest.approx({
        "corrente": 2, "tensao": 10, "resistencia_externa": 5, "potencia_total": 24,
        "potencia_util": 20, "potencia_dissipada": 4, "rendimento": 10 / 12,
    })


@pytest.mark.parametrize("dado", [{}, {"corrente": 12}, {"corrente": 20}, {"tensao": 12}, {"tensao": 5, "corrente": 1}, {"resistencia_externa": 0}])
def test_gerador_invalido(dado):
    with pytest.raises(ErroCalculo):
        resolver_gerador(12, 1, **dado)


@pytest.mark.parametrize("dados", [{"capacitancia": 50, "tensao": 12}, {"capacitancia": 50, "carga": 600}, {"tensao": 12, "carga": 600}])
def test_capacitor(dados):
    v = resolver_capacitor(**dados).valores
    assert v == pytest.approx({"capacitancia": 50, "tensao": 12, "carga": 600, "energia": 0.0036})


@pytest.mark.parametrize("dados", [{"tensao": 1}, {"tensao": 1, "carga": 1, "capacitancia": 1}, {"tensao": 0, "carga": 1}])
def test_capacitor_invalido(dados):
    with pytest.raises(ErroCalculo):
        resolver_capacitor(**dados)


@pytest.mark.parametrize("valor", [1e12, 1e-12, 1e-60, 0, -1e12])
@pytest.mark.parametrize(
    "rota, fixos, campos",
    [
        ("encontro-de-moveis", {}, ["v1", "s2", "v2", "s1"]),
        ("periodo-de-oscilacao", {"sistema": "pendulo"}, ["comprimento", "g"]),
        ("periodo-de-oscilacao", {"sistema": "pendulo"}, ["periodo", "g"]),
        ("periodo-de-oscilacao", {"sistema": "mola"}, ["massa", "periodo"]),
        ("nivel-sonoro", {}, ["intensidade"]),
        ("nivel-sonoro", {}, ["nivel"]),
        ("gerador-real", {}, ["fem", "resistencia_interna", "corrente"]),
        ("gerador-real", {}, ["fem", "resistencia_interna", "tensao"]),
        ("capacitor", {}, ["capacitancia", "carga"]),
    ],
)
def test_extremos_nao_quebram_a_api(rota, fixos, campos, valor):
    for campo in campos:
        r = cliente.post(f"/fisica/{rota}", json={**fixos, **dict.fromkeys(campos, 1), campo: valor})
        assert r.status_code in (200, 422), r.text
