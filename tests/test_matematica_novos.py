"""Aritmética, conjuntos, inequações, retas, cônicas, polinômios e complexos."""

import cmath
import json
import re
from math import cos, gcd, lcm, pi, radians, sin, sqrt
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.comum.modelos import ErroCalculo
from app.main import app
from app.matematica.analitica import resolver_circunferencia, resolver_conica, resolver_ponto_reta, resolver_retas
from app.matematica.aritmetica import resolver_mmc_mdc, resolver_regra_de_tres
from app.matematica.complexos import resolver_operacao, resolver_trigonometrica
from app.matematica.conjuntos import resolver as resolver_conjuntos
from app.matematica.estatistica import resolver_ponderada
from app.matematica.eventos import resolver as resolver_eventos
from app.matematica.inequacoes import resolver_modular, resolver_primeiro_grau, resolver_segundo_grau
from app.matematica.poligonos import resolver_poligono, resolver_setor
from app.matematica.polinomios import resolver_divisao, resolver_newton, resolver_raizes
from app.matematica.trigonometria import resolver_ciclo, resolver_funcao


@pytest.mark.parametrize("numeros", [[12, 18, 30], [7, 13], [1, 9], [8, 8], [999999937, 2], [360, 84, 126]])
def test_mmc_mdc(numeros):
    r = resolver_mmc_mdc(numeros)
    assert (r.valores["mmc"], r.valores["mdc"]) == (lcm(*numeros), gcd(*numeros))
    for n, fatores in zip(numeros, r.valores["fatoracoes"]):
        produto = 1
        for primo, expoente in fatores.items():
            produto *= int(primo) ** expoente
        assert produto == n


def proporcao(*fracoes):
    return ["composta" if len(fracoes) == 3 else "simples", [{"cima": c, "baixo": b} for c, b in fracoes]]


@pytest.mark.parametrize(
    "fracoes, valor",
    [
        ([(None, 12), (5, 3)], 20),
        ([(None, 6), (4, 3)], 8),  # 4 pedreiros em 6 dias; com 3, a fração é invertida
        ([(6, None), (3, 4)], 8),
        # 20 caminhões descarregam 160 m³ em 8 h. Quantos descarregam 125 m³ em 5 h?
        ([(None, 20), (125, 160), (8, 5)], 25),
        # 4 artesãs fazem 20 bonecas em 4 dias. Quantas bonecas fazem 8 artesãs em 6 dias?
        ([(None, 20), (8, 4), (6, 4)], 60),
        ([(60, 20), (8, 4), (None, 4)], 6),
        ([(60, 20), (8, None), (6, 4)], 4),
        ([(3, 2), (1, 2), (None, 1)], 3),
    ],
)
def test_regra_de_tres(fracoes, valor):
    for nome in ("x", "A", "oi"):
        r = resolver_regra_de_tres(*proporcao(*fracoes), nome)
        assert r.valores == {"variavel": nome, "valor": pytest.approx(valor)}
        assert r.resultado == f"{nome} = {valor}"
        assert r.passos[-1].startswith(f"{nome} = ") and r.passos[-1].endswith(f" = {valor}")


@pytest.mark.parametrize(
    "tipo, fracoes, variavel, mensagem",
    [
        ("composta", [(None, 1), (1, 2)], "x", "2 grandezas"),
        ("simples", [(None, 1), (1, 2), (1, 2)], "x", "2 grandezas"),
        ("simples", [(None, 0), (1, 2)], "x", "maiores que zero"),
        ("simples", [(1, 2), (1, 2)], "x", "menos um"),
        ("simples", [(None, 1), (None, 2)], "x", "menos um"),
        ("simples", [(None, 1), (1, 2)], "2x", "nome da variável"),
    ],
)
def test_regra_de_tres_recusa(tipo, fracoes, variavel, mensagem):
    with pytest.raises(ErroCalculo, match=mensagem):
        resolver_regra_de_tres(tipo, proporcao(*fracoes)[1], variavel)


def test_conjuntos():
    v = resolver_conjuntos([[1, 2, 2, 3], [3, 4]]).valores
    assert (v["uniao"], v["intersecao"], v["so"]) == ([1, 2, 3, 4], [3], {"A": [1, 2], "B": [4]})
    assert v["diagrama"] == {"conjuntos": ["A", "B"], "regioes": {"A": [1, 2], "AB": [3], "B": [4]}}
    assert "A ∩ B = ∅" in resolver_conjuntos([[1], [2]]).resultado
    assert "A ∪ B = {4, 5, 6}" in resolver_conjuntos([[4, 5], [5, 6]]).resultado
    assert "A ∪ B = {0,5; 1}" in resolver_conjuntos([[0.5], [1]]).resultado
    assert "A ⊂ B" in resolver_conjuntos([[1], [1, 2]]).explicacao


def test_tres_ou_mais_conjuntos():
    r = resolver_conjuntos([[1, 2, 3, 4], [3, 4, 5], [4, 5, 6]])
    assert r.resultado == "A ∪ B ∪ C = {1, 2, 3, 4, 5, 6}; A ∩ B ∩ C = {4}; Só em A = {1, 2}; Só em B = ∅; Só em C = {6}"
    assert r.valores["diagrama"]["regioes"] == {"A": [1, 2], "AB": [3], "ABC": [4], "BC": [5], "C": [6]}
    assert r.passos[-1].endswith("= 4 + 3 + 3 - 2 - 1 - 2 + 1 = 6")
    assert [s for s, _ in r.valores["legenda"]] == ["∅"]
    seis = resolver_conjuntos([[1, n] for n in range(2, 8)]).valores
    assert seis["intersecao"] == [1] and len(seis["uniao"]) == 7
    for quantos in (1, 7):
        with pytest.raises(ErroCalculo, match="2 a 6"):
            resolver_conjuntos([[1]] * quantos)


@pytest.mark.parametrize(
    "a, b, sinal, solucao",
    [(2, -6, "maior", "x > 3"), (-2, 6, "maior", "x < 3"), (-1, 0, "menor_igual", "x ≥ 0"), (3, 1, "menor", "x < -1/3")],
)
def test_inequacao_primeiro_grau(a, b, sinal, solucao):
    assert resolver_primeiro_grau(a, b, sinal).resultado == solucao


@pytest.mark.parametrize(
    "a, b, c, sinal, solucao",
    [
        (1, -5, 6, "menor", "2 < x < 3"),
        (1, -5, 6, "maior_igual", "x ≤ 2 ou x ≥ 3"),
        (-1, 5, -6, "maior", "2 < x < 3"),
        (-1, 5, -6, "menor", "x < 2 ou x > 3"),
        (1, -4, 4, "maior", "todo x real diferente de 2"),
        (1, -4, 4, "maior_igual", "todo x real"),
        (1, -4, 4, "menor", "não há solução real"),
        (1, -4, 4, "menor_igual", "x = 2"),
        (1, 0, 1, "maior", "todo x real"),
        (1, 0, 1, "menor", "não há solução real"),
        (-1, 0, -1, "menor", "todo x real"),
    ],
)
def test_inequacao_segundo_grau(a, b, c, sinal, solucao):
    assert resolver_segundo_grau(a, b, c, sinal).valores["solucao"] == solucao


def test_inequacao_com_raizes_irracionais():
    assert resolver_segundo_grau(1, 0, -2, "menor").valores["raizes"] == pytest.approx([-sqrt(2), sqrt(2)])
    # Raízes de tamanhos muito diferentes não podem perder precisão.
    pequena, grande = resolver_segundo_grau(1, -1e8, 1, "menor").valores["raizes"]
    assert pequena * grande == pytest.approx(1)


def test_modular():
    assert resolver_modular(2, -1, 5).valores["solucoes"] == [3, -2]
    assert resolver_modular(1, -4, 0).valores["solucoes"] == [4]
    assert resolver_modular(1, 1, -3).valores["solucoes"] == []


@pytest.mark.parametrize("angulo", [0, 30, 45, 60, 90, 135, 150, 180, 210, 240, 270, 300, 330, 360, 750, -45, -120, 37.5])
def test_ciclo(angulo):
    v = resolver_ciclo(angulo).valores
    assert v["seno"] == pytest.approx(sin(radians(angulo)), abs=1e-9)
    assert v["cosseno"] == pytest.approx(cos(radians(angulo)), abs=1e-9)
    assert (v["tangente"] is None) == (angulo % 180 == 90)


@pytest.mark.parametrize(
    "angulo, resultado",
    [
        (150, "sen = 1/2; cos = -√3 / 2; tg = -√3 / 3; em radianos: 5π / 6"),
        (225, "sen = -√2 / 2; cos = -√2 / 2; tg = 1; em radianos: 5π / 4"),
        (270, "sen = -1; cos = 0; tg = não existe; em radianos: 3π / 2"),
        (-60, "sen = -√3 / 2; cos = 1/2; tg = -√3; em radianos: -π / 3"),
    ],
)
def test_ciclo_com_valores_exatos(angulo, resultado):
    assert resolver_ciclo(angulo).resultado == resultado


def test_funcao_trigonometrica():
    r = resolver_funcao("seno", 1, -3, 2)
    assert r.valores == pytest.approx({"periodo": pi, "minimo": -2, "maximo": 4, "amplitude": 3})
    assert "Período = 4π" in resolver_funcao("cosseno", 0, 1, 0.5).resultado
    with pytest.raises(ErroCalculo):
        resolver_funcao("seno", 1, 0, 2)


def test_poligonos_e_setor():
    v = resolver_poligono(6, 2).valores
    assert (v["soma"], v["interno"], v["externo"], v["diagonais"]) == (720, 120, 60, 9)
    assert v["area"] == pytest.approx(6 * sqrt(3))
    assert resolver_poligono(4, 5).valores["area"] == pytest.approx(25)
    assert "area" not in resolver_poligono(20).valores
    s = resolver_setor(6, 60).valores
    assert (s["area"], s["arco"]) == pytest.approx((6 * pi, 2 * pi))
    with pytest.raises(ErroCalculo):
        resolver_setor(6, 361)


def test_retas():
    assert resolver_ponto_reta(3, 4, -5, 2, 6).valores["distancia"] == 5
    assert "pertence" in resolver_ponto_reta(1, 1, -2, 1, 1).explicacao
    r = resolver_retas(2, 1, -5, 1, -2, 0).valores
    assert r["posicao"] == "perpendiculares" and r["ponto"] == [2, 1]
    assert resolver_retas(1, 1, -3, 1, 2, -4).valores["ponto"] == [2, 1]
    assert resolver_retas(1, 2, 3, 2, 4, 6).valores["posicao"] == "coincidentes"
    assert resolver_retas(1, 2, 3, 2, 4, 7).valores["posicao"] == "paralelas"
    assert resolver_retas(0, 1, 2, 0, 3, 5).valores["posicao"] == "paralelas"
    with pytest.raises(ErroCalculo):
        resolver_retas(0, 0, 1, 1, 1, 1)


def test_circunferencia():
    g = resolver_circunferencia("geral", d=-4, e=6, f=-12)
    assert g.valores["centro"] == [2, -3] and g.valores["raio"] == 5
    c = resolver_circunferencia("centro", xc=2, yc=-3, raio=5)
    assert c.valores["geral"] == [-4, 6, -12]
    assert "x² + y² - 4x + 6y - 12 = 0" in c.resultado
    with pytest.raises(ErroCalculo, match="único ponto"):
        resolver_circunferencia("geral", d=0, e=0, f=0)
    with pytest.raises(ErroCalculo, match="negativo"):
        resolver_circunferencia("geral", d=0, e=0, f=1)
    with pytest.raises(ErroCalculo, match="centro"):
        resolver_circunferencia("centro", xc=1)


def test_conicas():
    e = resolver_conica("elipse", 5, 3).valores
    assert (e["c"], e["excentricidade"], e["focos_no_eixo"]) == (4, 0.8, "x")
    assert resolver_conica("elipse", 3, 5).valores["focos_no_eixo"] == "y"
    assert resolver_conica("elipse", 2, 2).valores["excentricidade"] == 0
    h = resolver_conica("hiperbole", 3, 4).valores
    assert h["c"] == 5 and h["assintota"] == pytest.approx(4 / 3)
    p = resolver_conica("parabola", p=4)
    assert p.valores == {"foco": [2, 0], "diretriz": -2} and p.resultado.startswith("y² = 8x")
    with pytest.raises(ErroCalculo):
        resolver_conica("parabola", 5, 3)


def test_eventos():
    simples = resolver_eventos("simples", favoraveis=2, total=6).valores
    assert (simples["fracao"], simples["complementar"]) == ("1/3", pytest.approx(2 / 3))
    for favoraveis, total in [(7, 6), (1, 0), (1, None), (None, 6)]:
        with pytest.raises(ErroCalculo):
            resolver_eventos("simples", favoraveis=favoraveis, total=total)
    assert resolver_eventos("uniao", 0.5, 0.4, 0.2).valores["probabilidade"] == 0.7
    assert resolver_eventos("independentes", 0.5, 0.5).valores["probabilidade"] == 0.25
    assert resolver_eventos("condicional", p_b=0.5, p_ab=0.25).valores["probabilidade"] == 0.5
    for dados in [("uniao", 0.9, 0.9, 0.1), ("uniao", 0.1, 0.5, 0.2), ("condicional", None, 0, 0), ("uniao", 50, 40, 20), ("uniao", 0.5)]:
        with pytest.raises(ErroCalculo):
            resolver_eventos(*dados)


def test_media_ponderada():
    assert resolver_ponderada([7, 5, 8], [2, 3, 5]).valores["media"] == 6.9
    for pesos in ([1], [0, 0], [1, -1]):
        with pytest.raises(ErroCalculo):
            resolver_ponderada([7, 5], pesos)


def avaliar(coeficientes, x):
    total = 0
    for c in coeficientes:
        total = total * x + c
    return total


@pytest.mark.parametrize(
    "p, d, q, r",
    [
        ([1, -6, 11, -6], [1, -2], [1, -4, 3], [0]),
        ([1, 0, 0, -1], [1, 1], [1, -1, 1], [-2]),
        ([2, 3, 0, 5], [1, 0, 1], [2, 3], [-2, 2]),
        ([4, 0, 2], [2], [2, 0, 1], [0]),
        ([1, 0, 0, 0], [1, 0, 0], [1, 0], [0]),
        ([0, 0, 1, 1], [1, 1], [1], [0]),
    ],
)
def test_divisao_de_polinomios(p, d, q, r):
    v = resolver_divisao(p, d).valores
    assert (v["quociente"], v["resto"]) == (q, r)
    for x in (-2, 0.5, 3):
        assert avaliar(p, x) == pytest.approx(avaliar(d, x) * avaliar(q, x) + avaliar(r, x))


def test_divisao_invalida():
    for p, d in [([1, 2], [0]), ([1], [1, 2])]:
        with pytest.raises(ErroCalculo):
            resolver_divisao(p, d)


@pytest.mark.parametrize(
    "p, raizes",
    [
        ([1, -6, 11, -6], [1, 2, 3]),
        ([1, -3, 3, -1], [1, 1, 1]),
        ([6, -5, -2, 1], [-0.5, 1 / 3, 1]),
        ([1, 0, -5, 0, 4], [-2, -1, 1, 2]),
        ([1, 0, -4, 0], [-2, 0, 2]),
        ([2, -4], [2]),
        ([1, -1, -2, 2], [-sqrt(2), 1, sqrt(2)]),
    ],
)
def test_raizes_de_polinomio(p, raizes):
    v = resolver_raizes(p).valores
    assert v["completo"] and sorted(v["raizes"]) == pytest.approx(raizes)


def test_raizes_complexas_e_nao_racionais():
    assert resolver_raizes([1, 0, 0, -1]).resultado == "x₁ = 1; x₂ = -0,5 + 0,866025i; x₃ = -0,5 - 0,866025i"
    assert resolver_raizes([1, 0, 1]).resultado == "x₁ = i; x₂ = -i"
    assert not resolver_raizes([1, 0, 0, -2]).valores["completo"]
    with pytest.raises(ErroCalculo):
        resolver_raizes([0, 5])


def test_newton():
    assert resolver_newton(1, 2, 4).valores["coeficientes"] == [1, 8, 24, 32, 16]
    assert resolver_newton(2, -3, 2).resultado == "(2x - 3)^2 = 4x² - 12x + 9"
    assert sum(resolver_newton(3, -1, 12).valores["coeficientes"]) == 2**12


@pytest.mark.parametrize("operacao, conta", [
    ("soma", lambda z, w: z + w), ("subtracao", lambda z, w: z - w),
    ("multiplicacao", lambda z, w: z * w), ("divisao", lambda z, w: z / w),
])
def test_complexos(operacao, conta):
    v = resolver_operacao(operacao, 3, 4, 1, -2).valores
    assert complex(v["real"], v["imaginaria"]) == pytest.approx(conta(3 + 4j, 1 - 2j))


@pytest.mark.parametrize("a, b, angulo", [(1, 1, 45), (0, 2, 90), (-3, 0, 180), (0, -1, 270), (1, -1, 315), (-1, sqrt(3), 120)])
def test_forma_trigonometrica(a, b, angulo):
    v = resolver_trigonometrica(a, b).valores
    assert v["argumento"] == pytest.approx(angulo)
    assert v["modulo"] == pytest.approx(abs(complex(a, b)))
    assert cmath.rect(v["modulo"], radians(v["argumento"])) == pytest.approx(complex(a, b))


def test_divisao_por_zero_complexa():
    with pytest.raises(ErroCalculo):
        resolver_operacao("divisao", 1, 1, 0, 0)
    with pytest.raises(ErroCalculo):
        resolver_trigonometrica(0, 0)


CATALOGO = json.loads((Path(__file__).parent.parent / "app/web/calculos.json").read_text(encoding="utf-8"))
MATEMATICA = {c["rota"]: c for c in CATALOGO[0]["calculos"]}


@pytest.mark.parametrize("rota", MATEMATICA)
@pytest.mark.parametrize("valor", [0, 1, -1, 1e12, -1e12, 1e-60, 1e-7, 0.1])
def test_valores_extremos_nao_derrubam(rota, valor):
    calculo = MATEMATICA[rota]
    campos = {c["nome"]: c for c in calculo["campos"] if "nome" in c}
    with TestClient(app, raise_server_exceptions=False) as cliente:
        entradas = [{k: (valor if campos[k]["tipo"] == "numero" else v) for k, v in calculo["exemplo"].items() if k in campos}]
        for nome, campo in campos.items():
            if campo["tipo"] in ("numero", "lista"):
                entradas.append({**calculo["exemplo"], nome: valor if campo["tipo"] == "numero" else [valor] * 3})
            elif campo["tipo"] == "escolha":
                entradas += [{**calculo["exemplo"], **{n: valor for n, c in campos.items() if c["tipo"] == "numero"}, nome: o} for o, _ in campo["opcoes"]]
        for entrada in entradas:
            r = cliente.post(f"/matematica/{rota}", json=entrada)
            assert r.status_code in (200, 422), (entrada, r.text)
            if r.status_code == 200:
                assert not re.search(r"\b(nan|inf|infinity)\b", r.text, re.IGNORECASE)
