import pytest
from fastapi.testclient import TestClient

from app.comum.formato import numero
from app.main import app

cliente = TestClient(app)


@pytest.mark.parametrize(
    "rota, corpo, resultado",
    [
        ("/matematica/segundo-grau", {"a": 1, "b": -5, "c": 6}, "x₁ = 3 e x₂ = 2"),
        ("/fisica/muv", {"v0": 0, "a": 4, "t": 5}, "v = 20 m/s e ΔS = 50 m"),
        ("/quimica/massa-molar", {"formula": "H2O"}, "18,015 g/mol"),
        ("/genetica/cruzamento", {"genotipo1": "Aa", "genotipo2": "Aa"}, "Fenótipos: 3/4 A_, 1/4 aa (proporção 3 : 1)"),
    ],
)
def test_rotas(rota, corpo, resultado):
    r = cliente.post(rota, json=corpo)
    assert r.status_code == 200
    assert r.json()["resultado"] == resultado
    assert r.json()["passos"]


def test_erro_de_calculo():
    r = cliente.post("/matematica/segundo-grau", json={"a": 0, "b": 1, "c": 1})
    assert r.status_code == 422
    assert "1º grau" in r.json()["erro"]


@pytest.mark.parametrize("corpo", ['{"a": 1}', '{"a": NaN, "b": 1, "c": 1}', '{"a": 1e300, "b": 1, "c": 1}', "{"])
def test_entrada_invalida(corpo):
    r = cliente.post("/matematica/segundo-grau", content=corpo, headers={"Content-Type": "application/json"})
    assert r.status_code == 422
    assert "erro" in r.json()


@pytest.mark.parametrize(
    "valor, texto",
    [(0, "0"), (-2.5, "-2,5"), (1 / 3, "0,333333"), (100, "100"), (6.02e23, "6,02·10^23"), (0.00001, "1·10^-5")],
)
def test_formato_brasileiro(valor, texto):
    assert numero(valor) == texto
