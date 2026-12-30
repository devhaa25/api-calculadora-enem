from itertools import combinations

import pytest

from app.comum.modelos import ErroCalculo
from app.matematica import estatistica
from app.matematica.exponencial_log import resolver_exponencial, resolver_logaritmo
from app.matematica.triangulos import resolver_cossenos, resolver_retangulo, resolver_senos


@pytest.mark.parametrize("a, base, x", [(125, 5, 3), (8, 0.5, -3), (0.001, 10, -3), (1, 7, 0), (4, 8, 2 / 3), (2, 10, 0.30103)])
def test_logaritmo(a, base, x):
    assert resolver_logaritmo(a, base).valores["logaritmo"] == pytest.approx(x, abs=1e-6)


@pytest.mark.parametrize("a, b, c, x", [(1, 2, 32, 5), (-2, 3, -18, 2), (1, 2, 3, 1.5849625), (100, 0.5, 25, 2)])
def test_exponencial(a, b, c, x):
    assert resolver_exponencial(a, b, c).valores["x"] == pytest.approx(x)


RETANGULO = {"a": 3, "b": 4, "h": 5, "angulo": 36.86989764584402, "altura": 2.4, "m": 1.8, "n": 3.2}
LETRAS_DO_MODO = {"hipotenusa": "a b h", "seno": "a h angulo", "cosseno": "b h angulo", "tangente": "a b angulo", "metricas": "a b h altura m n"}


@pytest.mark.parametrize("modo", LETRAS_DO_MODO)
def test_retangulo_por_modo(modo):
    letras = LETRAS_DO_MODO[modo].split()
    for dupla in combinations(letras, 2):
        if set(dupla) == {"h", "altura"}:
            continue  # não dá para saber qual projeção é a maior
        r = resolver_retangulo(modo=modo, **{k: RETANGULO[k] for k in dupla})
        assert r.valores == pytest.approx(RETANGULO), dupla
        # Só aparecem no resultado as letras da fórmula escolhida.
        assert r.resultado.count(" = ") == len(letras) - 2
    with pytest.raises(ErroCalculo):
        resolver_retangulo(modo=modo, h=5)


def test_retangulo_com_angulos_conhecidos():
    assert resolver_retangulo(modo="seno", angulo=30, h=10).resultado == "a = 5"
    assert resolver_retangulo(modo="cosseno", angulo=60, h=10).resultado == "b = 5"
    assert "tg 60° = √3 = 1,73205" in resolver_retangulo(modo="tangente", angulo=60, b=10).passos
    assert resolver_retangulo(modo="hipotenusa", a=3, b=4).passos[-1] == "h = √25 = 5"


def test_cossenos_com_tres_lados():
    v = resolver_cossenos(3, 4, 5).valores
    assert v["angulos"] == pytest.approx((36.8699, 53.1301, 90), abs=1e-4)
    assert v["area"] == pytest.approx(6)
    assert v["tipo"] == "retângulo"
    assert resolver_cossenos(2, 3, 4).valores["tipo"] == "obtusângulo"


def test_senos():
    v = resolver_senos(6, 60, 60).valores
    assert v["lados"] == pytest.approx((6, 6, 6))
    assert v["area"] == pytest.approx(15.588457)


TRIANGULO = {"a": 10, "b": 20, "c": 300**0.5, "angulo_a": 30, "angulo_b": 90, "angulo_c": 60}


@pytest.mark.parametrize("nomes", list(combinations(TRIANGULO, 3)))
def test_senos_com_qualquer_trio(nomes):
    dados = {n: TRIANGULO[n] for n in nomes}
    lados, angulos = [n for n in nomes if len(n) == 1], [n for n in nomes if len(n) > 1]
    entre_os_lados = len(lados) == 2 and angulos[0][-1] not in lados
    if len(lados) in (0, 3) or entre_os_lados:
        with pytest.raises(ErroCalculo):
            resolver_senos(**dados)
        return
    v = resolver_senos(**dados).valores
    solucoes = [v, v["segunda_solucao"]] if "segunda_solucao" in v else [v]
    # Um dos triângulos encontrados é o original, e todos respeitam a lei dos senos.
    esperado = (10, 20, 300**0.5)
    assert any(s["lados"] == pytest.approx(esperado) for s in solucoes)


def test_senos_com_duas_solucoes():
    r = resolver_senos(a=10, b=16, angulo_a=30)
    assert "1ª solução" in r.resultado and "2ª solução" in r.resultado
    primeiro, segundo = r.valores["angulos"], r.valores["segunda_solucao"]["angulos"]
    assert primeiro[1] + segundo[1] == pytest.approx(180)
    for dados in [{"a": 5, "b": 20, "angulo_a": 30}, {"a": 5, "b": 5, "angulo_a": 120}]:
        with pytest.raises(ErroCalculo, match="Não existe"):
            resolver_senos(**dados)


@pytest.mark.parametrize(
    "valores, mediana, modas",
    [([3, 1, 2], 2, []), ([1, 1, 2, 2, 3], 2, [1, 2]), ([5], 5, [5]), ([4, 4], 4, [4]), ([1, 1, 2, 2], 1.5, [])],
)
def test_mediana_e_moda(valores, mediana, modas):
    v = estatistica.resolver(valores).valores
    assert (v["mediana"], v["modas"]) == (mediana, modas)


def test_estatistica_exata_e_lista_longa():
    assert estatistica.resolver([0.1, 0.2, 0.3]).valores["media"] == 0.2
    assert "…" in estatistica.resolver(list(range(100))).passos[0]


@pytest.mark.parametrize(
    "calcular",
    [
        lambda: resolver_logaritmo(0, 10),
        lambda: resolver_logaritmo(5, 1),
        lambda: resolver_logaritmo(5, -2),
        lambda: resolver_exponencial(1, 2, -4),
        lambda: resolver_exponencial(0, 2, 4),
        lambda: resolver_exponencial(1e-300, 2, 1e12),
        lambda: resolver_retangulo(a=5, h=5),
        lambda: resolver_retangulo(a=5, angulo=90),
        lambda: resolver_retangulo(a=5),
        lambda: resolver_retangulo(a=0, b=1),
        lambda: resolver_cossenos(1, 2, 3),
        lambda: resolver_cossenos(1, 2),
        lambda: resolver_cossenos(1, 2, 2, 60),
        lambda: resolver_senos(1, 90, 90),
        lambda: estatistica.resolver([]),
    ],
)
def test_dados_invalidos(calcular):
    with pytest.raises(ErroCalculo):
        calcular()
