"""Erros achados na revisão de conteúdo de Matemática: cada teste falhava antes da correção."""

import json
import shutil
import subprocess
from math import sqrt
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.comum.formato import numero
from app.main import app
from app.matematica.texto import fracao, raiz_simplificada

WEB = Path(__file__).parent.parent / "app/web"
cliente = TestClient(app)


def calcular(rota, **corpo):
    r = cliente.post(f"/matematica/{rota}", json=corpo)
    assert r.status_code == 200, r.text
    return r.json()


def recusar(rota, **corpo):
    r = cliente.post(f"/matematica/{rota}", json=corpo)
    assert r.status_code == 422, r.text
    return r.json()["erro"]


# ---------- frações digitadas: a tela envia 1/3 como 0,3333333333333333 ----------


def test_fracao_digitada_e_decimal_digitado():
    for baixo in range(1, 200):
        for cima in (1, 2, 7, baixo + 1):
            assert fracao(cima / baixo) == fracao(cima) / baixo
    # Decimais continuam exatamente como foram digitados.
    for texto in ("0.1", "0.333", "0.33333333", "2.4", "3.14159265", "0.00000001", "123456.789"):
        assert fracao(float(texto)) == fracao(texto)


@pytest.mark.parametrize("baixo", [3, 6, 7, 9, 11, 12])
def test_quadrado_perfeito_com_fracoes(baixo):
    r = calcular("segundo-grau", a=1, b=2 / baixo, c=1 / baixo**2)
    assert r["valores"]["delta"] == 0 and r["valores"]["raizes"] == [pytest.approx(-1 / baixo)]
    assert calcular("inequacao-segundo-grau", a=1, b=2 / baixo, c=1 / baixo**2, sinal="menor_igual")["resultado"] == f"x = -1/{baixo}"


def test_fracoes_nos_outros_calculos():
    assert calcular("posicao-de-retas", a1=1 / 3, b1=1, c1=0, a2=1, b2=3, c2=1)["valores"]["posicao"] == "paralelas"
    assert calcular("determinante", matriz=[[1 / 3, 1], [1, 3]])["valores"]["determinante"] == 0
    assert calcular("sistema-linear", coeficientes=[[1 / 3, 1], [1, 3]], termos=[1, 3])["resultado"] == "Infinitas soluções"
    assert calcular("probabilidade-de-eventos", tipo="uniao", p_a=5 / 6, p_b=1 / 6, p_ab=0)["valores"]["probabilidade"] == 1
    assert calcular("progressoes", tipo="aritmetica", a1=1 / 3, an=3, razao=1 / 3)["resultado"] == "n = 9"
    assert "constante" in recusar("funcao-racional", a=1 / 3, b=1, c=1, d=3)
    assert "um único ponto" in recusar("circunferencia", forma="geral", d=2 / 3, e=0, f=1 / 9)


# ---------- triângulos ----------


@pytest.mark.parametrize("a", [0.3, 0.6, 2.5, 5, 9, 10])
def test_lei_dos_senos_com_angulo_reto_tem_uma_solucao(a):
    r = calcular("lei-dos-senos", a=a, b=2 * a, angulo_a=30)
    assert "segunda_solucao" not in r["valores"] and "B = 90°" in r["resultado"]
    assert r["valores"]["lados"][2] == pytest.approx(a * sqrt(3))


@pytest.mark.parametrize("lados", [(0.1, 0.2, 0.3), (1.1, 2.2, 3.3), (0.7, 2.7, 3.4)])
def test_lados_alinhados_nao_formam_triangulo(lados):
    assert "não formam um triângulo" in recusar("lei-dos-cossenos", **dict(zip("abc", lados)))


def test_relacoes_metricas_nao_citam_o_angulo():
    assert "θ" not in calcular("triangulo-retangulo", modo="metricas", a=3, b=4)["explicacao"]


# ---------- progressões ----------


@pytest.mark.parametrize("a1, q, soma", [(1, 0.5, 2), (6, 1 / 3, 9), (100, 0.9, 1000), (1, 0.25, 1.333333)])
def test_soma_infinita_nao_tem_numero_de_termos(a1, q, soma):
    assert "soma infinita" in recusar("progressoes", tipo="geometrica", calcular="soma", a1=a1, razao=q, soma=soma)


@pytest.mark.parametrize("a1, q, soma, n", [(1, 0.5, 1.75, 3), (1, 0.5, 1.9990234375, 11), (1, 2, 1023, 10), (1, -0.5, 0.75, 3), (3, 0.1, 3.333333, 7)])
def test_soma_finita_continua_achando_n(a1, q, soma, n):
    assert calcular("progressoes", tipo="geometrica", calcular="soma", a1=a1, razao=q, soma=soma)["valores"]["n"] == n


@pytest.mark.parametrize("dados", [{"a1": 2, "an": 14, "n": 1}, {"a1": 2, "soma": 5, "n": 1}, {"a1": 2, "an": 14, "soma": 8}])
def test_pa_de_um_termo_so(dados):
    assert "único termo" in recusar("progressoes", tipo="aritmetica", calcular="soma", **dados)


# ---------- equações ----------


def test_conferencia_do_primeiro_grau_fecha():
    for a, b in [(49, -1), (11, 15), (0.1, 0.3), (-11, -15)]:
        assert calcular("primeiro-grau", a=a, b=b)["passos"][-1].endswith("= 0")


@pytest.mark.parametrize("coeficientes, resultado", [
    ([1, 0, -5, 0, 6], "x₁ = √3; x₂ = -√3; x₃ = √2; x₄ = -√2"),
    ([1, 0, -4, 0, -12], "x₁ = √6; x₂ = -√6; x₃ = √2·i; x₄ = -√2·i"),
    ([1, 0, 3, 0, 2], "x₁ = i; x₂ = -i; x₃ = √2·i; x₄ = -√2·i"),
    ([4, 0, -8, 0, 3], "x₁ = √6 / 2; x₂ = -√6 / 2; x₃ = √2 / 2; x₄ = -√2 / 2"),
    ([1, 0, -3, 0, 1], "x₁ = 1,61803; x₂ = -1,61803; x₃ = 0,618034; x₄ = -0,618034"),
    ([1, 0, -5, 0, 6, 0], "x₁ = 0; x₂ = √3; x₃ = -√3; x₄ = √2; x₅ = -√2"),
    ([1, 0, 1, 0, 1], "Não há raízes reais"),
    ([1, 0, -13, 0, 36], "x₁ = 2; x₂ = -2; x₃ = -3; x₄ = 3"),
])
def test_biquadradas(coeficientes, resultado):
    r = calcular("raizes-de-polinomio", coeficientes=coeficientes)
    assert r["resultado"] == resultado
    grau = len(coeficientes) - 1
    for x in r["valores"]["raizes"]:
        assert sum(c * x ** (grau - i) for i, c in enumerate(coeficientes)) == pytest.approx(0, abs=1e-9)


def test_polinomio_sem_metodo_nao_culpa_o_ensino_medio():
    r = calcular("raizes-de-polinomio", coeficientes=[1, 0, 0, -2])
    assert not r["valores"]["completo"] and "Esta calculadora só acha" in r["explicacao"]


def test_raiz_simplificada():
    casos = {(12, 1): "2√3", (1, 2): "√2 / 2", (9, 4): "1,5", (18, 25): "3√2 / 5", (2, 1): "√2"}
    assert {k: raiz_simplificada(fracao(k[0]) / k[1]) for k in casos} == casos


def test_explicacao_da_modular_conta_os_casos():
    textos = [calcular("equacao-modular", a=1, b=2, c=c)["explicacao"] for c in (-1, 0, 1)]
    assert "nunca é negativa" in textos[0] and "um caso só" in textos[1] and "dois casos" in textos[2]


# ---------- probabilidade, contagem e ciclo ----------


def test_binomial_nao_multiplica_por_zero():
    r = calcular("probabilidade-binomial", n=1000, k=500, p=0.3)
    assert r["valores"]["probabilidade"] == pytest.approx(3.47916e-40, rel=1e-5)
    assert not any("= 0, igual" in p or "·0 =" in p for p in r["passos"])
    assert calcular("probabilidade-binomial", n=1000, k=1000, p=0.01)["resultado"].startswith("P menor que")


def test_uma_possibilidade_no_singular():
    assert calcular("combinatoria", tipo="combinacao", n=5, p=5)["resultado"] == "1 possibilidade"


@pytest.mark.parametrize("angulo, tangente", [(89.99999999999, 5.72958e12), (89.9999999, 572957795.13), (269.9999999, 572957795.13)])
def test_angulo_quase_reto_tem_tangente(angulo, tangente):
    assert calcular("ciclo-trigonometrico", angulo=angulo)["valores"]["tangente"] == pytest.approx(tangente, rel=1e-3)


# ---------- textos ----------


def test_inteiros_grandes_sem_perder_algarismos():
    assert numero(137846528820) == "137846528820" and numero(1234567891.0) == "1234567891"
    assert numero(9e9) == "9·10^9" and numero(1.5e11) == "1,5·10^11" and numero(10**15 + 1) == "1·10^15"
    assert "{1000000001, 1000000002}" in calcular("conjuntos", conjuntos=[[1000000001], [1000000002]])["resultado"]


def test_denominador_com_parenteses():
    r = calcular("regra-de-tres", tipo="composta", variavel="x", fracoes=[{"cima": 6, "baixo": 20}, {"cima": 8, "baixo": None}, {"cima": 6, "baixo": 4}])
    assert "Multiplicando as frações: 6 / 20 = 48 / (4·x)" in r["passos"]


def test_nomes_dos_poligonos():
    titulos = {n: calcular("geometria-plana", figura="poligono", n=n)["titulo"] for n in (3, 4, 5, 13)}
    assert titulos == {3: "Triângulo equilátero", 4: "Quadrado", 5: "Pentágono regular", 13: "Polígono regular de 13 lados"}


def test_textos_das_retas_e_da_elipse():
    assert "ponto de encontro" not in calcular("posicao-de-retas", a1=1, b1=1, c1=0, a2=2, b2=2, c2=1)["explicacao"]
    assert "infinitas soluções" in calcular("posicao-de-retas", a1=1, b1=1, c1=1, a2=2, b2=2, c2=2)["explicacao"]
    assert "c² = b² - a²" in calcular("conicas", curva="elipse", a=3, b=5)["formula"]
    assert "semieixos são iguais" in calcular("conicas", curva="elipse", a=5, b=5)["passos"][1]


@pytest.mark.parametrize("ruim", [0, 2.5, -4])
def test_mdc_diz_o_que_corrigir(ruim):
    assert "inteiros maiores que zero" in recusar("mmc-mdc", numeros=[ruim, 4])
    assert "inteiros maiores que zero" in recusar("divisores", numero_inteiro=ruim)


def test_contas_da_inversa():
    dois = calcular("determinante", matriz=[[3, 5], [1, 2]])["passos"]
    assert any(p.endswith("[2 -5; -1 3]") and "troque de lugar" in p for p in dois)
    tres = " ".join(calcular("determinante", matriz=[[1, 2, 3], [0, 1, 4], [5, 6, 0]])["passos"])
    assert "C₁₂ = -(0·0 - 4·5) = 20" in tres and "linhas viram colunas: [-24 18 5; 20 -15 -4; -5 4 1]" in tres


# ---------- gráficos ----------

RETAS = [([1, 2, 3], 3), ([1, 3, 3], 3), ([3, -3, 1], 0.1), ([1, -6, 2], 0.1), ([-6, 2, -3], 3), ([3, 4, 5], 7)]
NA_RETA = [(0.1, 0.2, -0.3, 1, 1), (0.1, 0.7, -0.8, 1, 1), (-0.7, -12, 4.9, 7, 0)]
ROTEIRO = """
const { funcao } = await import("./funcoes.js");
const { marcas, rotular } = await import("./desenhos.js");
let texto = "";
for await (const parte of process.stdin) texto += parte;
console.log(JSON.stringify({
  graficos: JSON.parse(texto).map(([rota, corpo, valores]) => funcao(rota, corpo, valores)),
  semLargura: marcas(-0.45, -0.4499999999999999),
  rotulos: [1234567, 1000000001, 9e9, 0.1234567].map(rotular),
}));
"""


@pytest.fixture(scope="module")
def graficos(tmp_path_factory):
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    casos = []
    for (a, b, c), k in RETAS:
        a2, b2, c2 = (round(v * k, 9) for v in (a, b, c))
        casos.append(("posicao-de-retas", {"a1": a, "b1": b, "c1": c, "a2": a2, "b2": b2, "c2": c2}))
        casos.append(("sistema-linear", {"coeficientes": [[a, b], [a2, b2]], "termos": [-c, -c2]}))
    for a, b, c, x0, y0 in NA_RETA:
        for rota in ("distancia-ponto-reta", "reta-por-um-ponto"):
            casos.append((rota, {"a": a, "b": b, "c": c, "x0": x0, "y0": y0}))
    casos.append(("raizes-de-polinomio", {"coeficientes": [1, 0, -4, 0, 4]}))
    casos.append(("raizes-de-polinomio", {"coeficientes": [1, 0, -4, 0, -12]}))
    casos = [(rota, corpo, calcular(rota, **corpo)["valores"]) for rota, corpo in casos]
    pasta = tmp_path_factory.mktemp("web")
    for arquivo in WEB.glob("*.js"):
        shutil.copy(arquivo, pasta)
    (pasta / "package.json").write_text('{"type": "module"}')
    (pasta / "roteiro.js").write_text(ROTEIRO, encoding="utf-8")
    # Antes da correção, um só destes casos gastava cerca de 2 s e 2,6 GB até falhar.
    execucao = subprocess.run([node, pasta / "roteiro.js"], input=json.dumps(casos), capture_output=True, text=True, timeout=30)
    assert execucao.returncode == 0, execucao.stderr[-2000:]
    return casos, json.loads(execucao.stdout)


def test_pontos_quase_iguais_nao_travam_o_grafico(graficos):
    casos, saida = graficos
    assert saida["semLargura"] == []
    for (rota, corpo, _), g in zip(casos, saida["graficos"]):
        assert g["x"][1] - g["x"][0] > 0.1, (rota, corpo)
        assert 3 <= len(g["marcasX"]) <= 60 and len(g["marcasY"]) <= 60, (rota, corpo)


def test_legenda_das_retas_concorda_com_a_resposta(graficos):
    casos, saida = graficos
    for (rota, corpo, valores), g in zip(casos, saida["graficos"]):
        if rota in ("posicao-de-retas", "sistema-linear"):
            assert valores.get("posicao", "coincidentes") == "coincidentes" and "mesma reta" in g["notas"][0], (rota, corpo)


def test_grafico_das_biquadradas(graficos):
    dupla, com_complexas = graficos[1]["graficos"][-2:]
    assert [(p["nome"], round(p["x"], 5), p["papeis"]) for p in dupla["pontos"]] == [("x₁", 1.41421, ["raiz dupla"]), ("x₂", -1.41421, ["raiz dupla"])]
    assert [round(p["x"], 5) for p in com_complexas["pontos"]] == [2.44949, -2.44949]
    assert not any("não racion" in nota for g in (dupla, com_complexas) for nota in g["notas"])


def test_rotulos_inteiros_nao_perdem_algarismos(graficos):
    assert graficos[1]["rotulos"] == ["1234567", "1000000001", "9·10⁹", "0,123457"]
