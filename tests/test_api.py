import pytest
from fastapi.testclient import TestClient

from app.comum.formato import numero
from app.main import app

cliente = TestClient(app)


@pytest.mark.parametrize(
    "rota, corpo, resultado",
    [
        ("/matematica/segundo-grau", {"a": 1, "b": -5, "c": 6}, "x₁ = 3; x₂ = 2"),
        ("/matematica/primeiro-grau", {"a": 2, "b": -6}, "x = 3"),
        ("/matematica/progressoes", {"tipo": "aritmetica", "a1": 2, "razao": 3, "n": 10}, "aₙ = 29"),
        ("/matematica/progressoes", {"tipo": "aritmetica", "calcular": "soma", "a1": 2, "an": 29, "n": 10}, "Sₙ = 155"),
        ("/matematica/progressoes", {"tipo": "geometrica", "calcular": "soma", "a1": 8, "razao": 0.5, "n": 3}, "Sₙ = 14; Soma infinita = 16"),
        ("/matematica/geometria-espacial", {"figura": "esfera", "raio": 1}, "Volume = 4/3·π u³; Área da superfície = 4π u²"),
        ("/matematica/progressoes", {"tipo": "geometrica", "a1": 3, "razao": 2, "n": 5}, "aₙ = 48"),
        ("/matematica/progressoes", {"tipo": "geometrica", "a1": 1, "an": 4, "n": 3}, "q = 2; ou q = -2"),
        ("/matematica/logaritmo", {"logaritmando": 1000}, "log de 1000 na base 10 = 3"),
        ("/matematica/exponencial", {"a": 3, "b": 2, "c": 24}, "x = 3"),
        ("/matematica/triangulo-retangulo", {"h": 10, "angulo": 30}, "a = 5; b = 8,66025; altura = 4,33013; m = 2,5; n = 7,5"),
        ("/matematica/lei-dos-cossenos", {"a": 5, "b": 8, "angulo_c": 60}, "c = 7; A = 38,2132°; B = 81,7868°"),
        ("/matematica/lei-dos-senos", {"a": 10, "angulo_a": 30, "angulo_b": 90}, "b = 20; c = 17,3205; C = 60°"),
        ("/matematica/estatistica", {"valores": [2, 4, 4, 4, 5, 5, 7, 9]}, "Média = 5; Mediana = 4,5; Moda: 4; Desvio padrão = 2; Variância = 4; Amplitude = 7; Quantidade de dados: n = 8"),
        ("/fisica/muv", {"v0": 0, "a": 4, "t": 5}, "v = 20 m/s; ΔS = 50 m"),
        ("/fisica/segunda-lei-newton", {"massa": 5, "aceleracao": 3}, "F = 15 N"),
        ("/fisica/bloco", {"massa": 2, "forca": 10, "atrito": 0.2}, "a = 3 m/s², no sentido da força"),
        ("/fisica/trabalho", {"forca": 10, "deslocamento": 4, "angulo": 60, "tempo": 5}, "τ = 20 J; P = 4 W"),
        ("/fisica/energia-mecanica", {"massa": 2, "h0": 5, "h": 0}, "v = 10 m/s"),
        ("/fisica/lei-de-ohm", {"tensao": 12, "resistencia": 4}, "i = 3 A; P = 36 W"),
        ("/fisica/resistores", {"resistores": [6, 3], "associacao": "paralelo", "tensao": 12}, "Req = 2 Ω; i = 6 A"),
        ("/quimica/massa-molar", {"formula": "H2O"}, "M = 18,015 g/mol; H = 11,19%; O = 88,81%"),
        ("/quimica/balanceamento", {"equacao": "H2 + O2 -> H2O"}, "2 H2 + O2 → 2 H2O"),
        (
            "/quimica/estequiometria",
            {"equacao": "N2 + H2 -> NH3", "conhecidos": [{"substancia": "N2", "quantidade": 2, "unidade": "mol"}], "alvo": "NH3"},
            "m(NH3) = 68,124 g; n(NH3) = 4 mol",
        ),
        ("/quimica/concentracao", {"soluto": "NaCl", "massa": 58.44, "volume": 2}, "ℳ = 0,5 mol/L; C = 29,22 g/L"),
        ("/quimica/diluicao", {"c1": 2, "v1": 100, "v2": 400}, "C₂ = 0,5; Solvente adicionado = 300"),
        ("/quimica/ph", {"h": 0.001}, "pH = 3; pOH = 11; Meio ácido"),
        ("/genetica/cruzamento", {"genotipo1": "Aa", "genotipo2": "Aa"}, "Fenótipos: 3/4 A_, 1/4 aa; Proporção 3 : 1; Genótipos: 1/4 AA, 1/2 Aa, 1/4 aa"),
        ("/genetica/tipos-sanguineos", {"mae": "Ai", "pai": "Bi"}, "Tipos possíveis: 1/4 AB, 1/4 A, 1/4 B, 1/4 O"),
        (
            "/genetica/ligada-ao-sexo",
            {"mae": "XAXa", "pai": "XAY"},
            "Filhas afetadas: 0%; Filhos homens afetados: 1/2 (50%); Total de afetados: 1/4 (25%)",
        ),
        ("/genetica/hardy-weinberg", {"recessivos": 0.04}, "p = 0,8; q = 0,2; AA = 0,64; Aa = 0,32; aa = 0,04"),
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


@pytest.mark.parametrize("corpo", ['{"a": 1}', '{"a": NaN, "b": 1, "c": 1}', '{"a": 1e300, "b": 1, "c": 1}', '{"a": 5e-324, "b": 1, "c": 1}', "{"])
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
