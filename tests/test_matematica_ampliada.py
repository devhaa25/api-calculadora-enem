from math import pi

import pytest

from app.comum.formato import dinheiro, exato
from app.comum.modelos import ErroCalculo
from app.matematica.combinatoria import resolver_binomial, resolver_contagem
from app.matematica.financeira import resolver_juros, resolver_variacoes
from app.matematica.geometria import ESPACIAIS, PLANAS, resolver_dois_pontos, resolver_figura
from app.matematica.matrizes import resolver_determinante, resolver_operacao, resolver_sistema


@pytest.mark.parametrize(
    "dados, total",
    [
        (("combinacao", 10, 3), 120),
        (("combinacao", 5, 0), 1),
        (("combinacao", 60, 6), 50063860),
        (("arranjo", 5, 2), 20),
        (("permutacao", 5), 120),
        (("permutacao", 0), 1),
        (("permutacao", 6, None, [3, 2]), 60),  # anagramas de BANANA
        (("permutacao", 170), None),
    ],
)
def test_contagem(dados, total):
    achado = resolver_contagem(*dados).valores["total"]
    assert total is None or achado == total


def test_probabilidades():
    passos = resolver_binomial(4, 1, 0.5).passos
    assert "C(4,1) = 4! / (1!·3!) = 4" in passos
    assert "As ordens são: SFFF, FSFF, FFSF, FFFS (S = sucesso, F = fracasso)" in passos
    assert "C(5,3) = 5! / (3!·2!) = 5·4 / (2·1) = 10" in resolver_binomial(5, 3, 0.5).passos
    assert resolver_binomial(1000, 500, 0.5).valores["probabilidade"] == pytest.approx(0.0252, abs=1e-4)
    assert resolver_binomial(5, 3, 0.5).valores["probabilidade"] == 0.3125
    assert resolver_binomial(3, 0, 0).valores["probabilidade"] == 1
    assert sum(resolver_binomial(8, k, 0.3).valores["probabilidade"] for k in range(9)) == pytest.approx(1)


@pytest.mark.parametrize("falta", ["capital", "taxa", "tempo", "montante"])
@pytest.mark.parametrize("regime, montante", [("simples", 1240), ("compostos", 1268.2417945625455)])
def test_juros(regime, montante, falta):
    caso = {"capital": 1000, "taxa": 2, "tempo": 12, "montante": montante}
    v = resolver_juros(regime, **{k: x for k, x in caso.items() if k != falta}).valores
    assert v == pytest.approx({**caso, "juros": montante - 1000})


def test_variacoes():
    r = resolver_variacoes(200, [10, -10])
    assert (r.valores["final"], r.valores["variacao_total"]) == (198, -1)
    assert r.valores["etapas"] == [["Valor inicial", "R$ 200,00"], ["Aumento de 10%", "R$ 220,00"], ["Desconto de 10%", "R$ 198,00"]]
    assert r.resultado == "Valor final = R$ 198,00; Variação total: desconto de 1%"
    assert resolver_variacoes(200, [-100]).valores["final"] == 0


@pytest.mark.parametrize(
    "matriz, det, inversa",
    [
        ([[4]], 4, [["0,25"]]),
        ([[1, 2], [3, 4]], -2, [["-2", "1"], ["1,5", "-0,5"]]),
        ([[2, 0, 0], [0, 3, 0], [0, 0, 1]], 6, [["0,5", "0", "0"], ["0", "1/3", "0"], ["0", "0", "1"]]),
        ([[1, 2, 3], [0, 1, 4], [5, 6, 0]], 1, [["-24", "18", "5"], ["20", "-15", "-4"], ["-5", "4", "1"]]),
        ([[1, 2], [2, 4]], 0, None),
    ],
)
def test_determinante(matriz, det, inversa):
    r = resolver_determinante(matriz)
    assert r.valores["determinante"] == det
    assert r.valores.get("matriz") == inversa
    assert any(p.startswith("det") and p.endswith(f"= {det}") for p in r.passos)  # Sarrus confere com Laplace


def test_operacoes_com_matrizes():
    a, b = [[1, 2], [3, 4]], [[5, 6], [7, 8]]
    assert resolver_operacao("multiplicacao", a, b).valores["matriz"] == [["19", "22"], ["43", "50"]]
    assert resolver_operacao("multiplicacao", [[1, 2, 3]], [[1], [2], [3]]).valores["matriz"] == [["14"]]
    assert resolver_operacao("subtracao", a, b).resultado == "A - B = [-4 -4; -4 -4]"
    assert resolver_determinante([[1, 2], [2, 4]]).resultado == "det A = 0; A matriz não tem inversa"
    assert resolver_operacao("soma", a, b).valores["matriz"] == [["6", "8"], ["10", "12"]]
    assert resolver_operacao("subtracao", a, b).valores["matriz"] == [["-4", "-4"], ["-4", "-4"]]


@pytest.mark.parametrize(
    "a, b, solucao",
    [
        ([[1, 1], [2, -1]], [5, 1], {"x": 2, "y": 3}),
        ([[1, 1, 1], [1, -1, 1], [2, 1, -1]], [6, 2, 1], {"x": 1, "y": 2, "z": 3}),
    ],
)
def test_sistema_determinado(a, b, solucao):
    assert resolver_sistema(a, b).valores["solucao"] == solucao


@pytest.mark.parametrize(
    "a, b, resultado",
    [
        ([[1, 1], [2, 2]], [3, 6], "Infinitas soluções"),
        ([[1, 1], [2, 2]], [3, 7], "Não há solução"),
        ([[1, 1, 1], [1, 1, 1], [1, 1, 1]], [1, 1, 2], "Não há solução"),
        ([[0, 0], [0, 0]], [0, 0], "Infinitas soluções"),
    ],
)
def test_sistema_sem_solucao_unica(a, b, resultado):
    assert resolver_sistema(a, b).resultado == resultado


@pytest.mark.parametrize(
    "figuras, figura, medidas, esperado",
    [
        (PLANAS, "quadrado", {"lado": 3}, [9, 12, 4.2426407]),
        (PLANAS, "retangulo", {"base": 4, "altura": 3}, [12, 14, 5]),
        (PLANAS, "triangulo", {"base": 4, "altura": 3}, [6]),
        (PLANAS, "trapezio", {"base": 10, "base_menor": 6, "altura": 4}, [32]),
        (PLANAS, "losango", {"diagonal_maior": 8, "diagonal_menor": 6}, [24, 5, 20]),
        (PLANAS, "hexagono", {"lado": 2}, [10.3923048, 12]),
        (PLANAS, "circulo", {"raio": 5}, [25 * pi, 10 * pi]),
        (ESPACIAIS, "cubo", {"lado": 2}, [8, 24, 3.4641016]),
        (ESPACIAIS, "paralelepipedo", {"comprimento": 2, "largura": 3, "altura": 6}, [36, 72, 7]),
        (ESPACIAIS, "cilindro", {"raio": 3, "altura": 10}, [90 * pi, 78 * pi]),
        (ESPACIAIS, "cone", {"raio": 3, "altura": 4}, [12 * pi, 5, 24 * pi]),
        (ESPACIAIS, "piramide", {"lado": 6, "altura": 4}, [48, 5, 96]),
        (ESPACIAIS, "esfera", {"raio": 3}, [36 * pi, 36 * pi]),
    ],
)
def test_figuras(figuras, figura, medidas, esperado):
    assert list(resolver_figura(figuras, figura, **medidas).valores.values()) == pytest.approx(esperado)


@pytest.mark.parametrize(
    "pontos, reta",
    [
        ((1, 2, 4, 6), "y = (4/3)x + 2/3"),
        ((0, 0, 1, 1), "y = x"),
        ((0, 1, 1, 0), "y = -x + 1"),
        ((0, -3, 2, 1), "y = 2x - 3"),
        ((1, 5, 4, 5), "y = 5"),
        ((1, 0, 4, 0), "y = 0"),
        ((2, 1, 2, 5), "x = 2"),
    ],
)
def test_reta_por_dois_pontos(pontos, reta):
    assert resolver_dois_pontos(*pontos).resultado.endswith(f"reta: {reta}")


def test_distancia_e_ponto_medio():
    v = resolver_dois_pontos(-1, -2, 2, 2).valores
    assert (v["distancia"], v["ponto_medio"]) == (5, [0.5, 0])


def test_formatos():
    assert dinheiro(1234567.891) == "R$ 1.234.567,89"
    assert [exato(x) for x in (0.25, 3, -2)] == ["0,25", "3", "-2"]


@pytest.mark.parametrize(
    "calcular",
    [
        lambda: resolver_contagem("combinacao", 5),
        lambda: resolver_contagem("arranjo", 5, 6),
        lambda: resolver_contagem("permutacao", 171),
        lambda: resolver_contagem("permutacao", 4, None, [3, 2]),
        lambda: resolver_binomial(5, 6, 0.5),
        lambda: resolver_binomial(5, 2, 50),
        lambda: resolver_juros("simples", capital=100, taxa=1),
        lambda: resolver_juros("simples", capital=100, tempo=1, montante=90),
        lambda: resolver_juros("compostos", capital=1e12, taxa=1e12, tempo=1e12),
        lambda: resolver_juros("compostos", capital=1e12, taxa=900, tempo=300),
        lambda: resolver_variacoes(100, [-101]),
        lambda: resolver_determinante([[1, 2, 3], [4, 5, 6]]),
        lambda: resolver_determinante([[1, 2], [3]]),
        lambda: resolver_operacao("soma", [[1]], [[1, 2]]),
        lambda: resolver_operacao("multiplicacao", [[1, 2]], [[1, 2]]),
        lambda: resolver_sistema([[1, 2], [3, 4]], [1]),
        lambda: resolver_figura(PLANAS, "circulo"),
        lambda: resolver_figura(PLANAS, "quadrado", lado=0),
        lambda: resolver_figura(PLANAS, "trapezio", base=1, base_menor=2, altura=1),
        lambda: resolver_dois_pontos(1, 1, 1, 1),
    ],
)
def test_dados_invalidos(calcular):
    with pytest.raises(ErroCalculo):
        calcular()
