from math import pi, sqrt

import pytest

from app.comum.modelos import ErroCalculo
from app.fisica.movimentos import resolver_circular, resolver_colisao, resolver_lancamento
from app.fisica.optica import resolver_imagem, resolver_refracao
from app.fisica.termologia import resolver_equilibrio, resolver_maquina, resolver_primeira_lei, resolver_temperatura


@pytest.mark.parametrize(
    "dados, tempo, alcance, altura",
    [
        ({"v0": 20, "angulo": 30}, 2, 20 * sqrt(3), 5),
        ({"v0": 10, "angulo": 0, "altura": 20}, 2, 20, 20),
        ({"v0": 20, "angulo": 90}, 4, 0, 20),
        ({"v0": 10, "angulo": 90, "altura": 15}, 3, 0, 20),
    ],
)
def test_lancamento(dados, tempo, alcance, altura):
    v = resolver_lancamento(**dados).valores
    assert (v["tempo"], v["alcance"], v["altura_maxima"]) == pytest.approx((tempo, alcance, altura))


@pytest.mark.parametrize("dado", [{"periodo": 4}, {"frequencia": 0.25}, {"velocidade": pi}])
def test_circular(dado):
    v = resolver_circular(2, **dado).valores
    assert list(v.values()) == pytest.approx([4, 0.25, pi / 2, pi, pi**2 / 2])


@pytest.mark.parametrize(
    "dados, v1, v2, perda",
    [
        ((2, 6, 4, 0, 0), 2, 2, 24),
        ((3, 5, 3, -2, 1), -2, 5, 0),  # massas iguais trocam de velocidade
        ((2, 6, 4, 0, 0.5), 0, 3, 18),
    ],
)
def test_colisao(dados, v1, v2, perda):
    v = resolver_colisao(*dados).valores
    assert (v["v1"], v["v2"], v["energia_perdida"]) == pytest.approx((v1, v2, perda))


@pytest.mark.parametrize("dado", [{"celsius": 100}, {"fahrenheit": 212}, {"kelvin": 373}])
def test_temperatura(dado):
    assert list(resolver_temperatura(**dado).valores.values()) == pytest.approx([100, 212, 373])


def test_termodinamica():
    v = resolver_equilibrio(200, 1, 80, 300, 1, 20).valores
    assert (v["temperatura_final"], v["calor_trocado"]) == pytest.approx((44, 7200))
    for dados in ({"calor": 500, "trabalho": 200}, {"calor": 500, "energia_interna": 300}, {"trabalho": 200, "energia_interna": 300}):
        assert resolver_primeira_lei(**dados).valores == {"calor": 500, "trabalho": 200, "energia_interna": 300}
    v = resolver_maquina(1000, 700, None, 500, 300).valores
    assert (v["rendimento"], v["carnot"], v["possivel"]) == (pytest.approx(0.3), pytest.approx(0.4), True)
    assert not resolver_maquina(1000, None, 500, 500, 300).valores["possivel"]
    assert resolver_maquina(None, 700, 300).valores["calor_quente"] == 1000


@pytest.mark.parametrize(
    "foco, objeto, imagem, aumento, descricao",
    [
        (20, 30, 60, -2, "real, invertida e maior"),
        (20, 40, 40, -1, "real, invertida e do mesmo tamanho"),
        (20, 10, -20, 2, "virtual, direita e maior"),
        (-20, 20, -10, 0.5, "virtual, direita e menor"),
    ],
)
def test_imagem(foco, objeto, imagem, aumento, descricao):
    for dados in ({"foco": foco, "objeto": objeto}, {"foco": foco, "imagem": imagem}, {"objeto": objeto, "imagem": imagem}):
        r = resolver_imagem(**dados)
        assert list(r.valores.values()) == pytest.approx([foco, objeto, imagem, aumento])
        assert descricao in r.resultado


def test_refracao():
    assert resolver_refracao(1, 1.5, 30).valores["angulo"] == pytest.approx(19.4712206)
    v = resolver_refracao(sqrt(2), 1, 45 + 1e-9).valores
    assert v["angulo_limite"] == pytest.approx(45)
    assert resolver_refracao(1.5, 1, 60).resultado.startswith("Reflexão total")


@pytest.mark.parametrize(
    "calcular",
    [
        lambda: resolver_lancamento(10),
        lambda: resolver_lancamento(10, 100),
        lambda: resolver_circular(1),
        lambda: resolver_circular(1, periodo=1, frequencia=1),
        lambda: resolver_colisao(1, 2, 1, 3),
        lambda: resolver_colisao(1, 2, 1, 0, 2),
        lambda: resolver_temperatura(),
        lambda: resolver_temperatura(celsius=-300),
        lambda: resolver_primeira_lei(calor=1),
        lambda: resolver_maquina(100, 200),
        lambda: resolver_maquina(100, 50, None, 300, 400),
        lambda: resolver_maquina(100, 50, None, 300),
        lambda: resolver_imagem(foco=20, objeto=20),
        lambda: resolver_imagem(foco=20),
        lambda: resolver_imagem(foco=-20, imagem=10),
        lambda: resolver_refracao(0.5, 1, 10),
        lambda: resolver_refracao(1, 1, 90),
    ],
)
def test_dados_invalidos(calcular):
    with pytest.raises(ErroCalculo):
        calcular()
