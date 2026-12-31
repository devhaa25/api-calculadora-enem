"""Contas dos gráficos de funções (app/web/funcoes.js), conferidas com node."""

import json
import shutil
import subprocess
from math import hypot
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

WEB = Path(__file__).parent.parent / "app/web"
cliente = TestClient(app)

CASOS = [
    ("primeiro-grau", {"a": 2, "b": -6}),
    ("primeiro-grau", {"a": -3, "b": 0}),
    ("inequacao-primeiro-grau", {"a": -2, "b": 6, "sinal": "maior"}),
    ("inequacao-segundo-grau", {"a": 1, "b": -5, "c": 6, "sinal": "maior_igual"}),
    ("inequacao-segundo-grau", {"a": 1, "b": 2, "c": 1, "sinal": "menor_igual"}),
    ("inequacao-segundo-grau", {"a": 1, "b": 0, "c": 1, "sinal": "menor"}),
    ("equacao-modular", {"a": 2, "b": -1, "c": 5}),
    ("equacao-modular", {"a": 1, "b": 1, "c": -1}),
    ("exponencial", {"a": 3, "b": 2, "c": 24}),
    ("exponencial", {"b": 0.5, "c": 8}),
    ("exponencial", {"a": -2, "b": 3, "c": -18}),
    ("logaritmo", {"logaritmando": 8, "base": 2}),
    ("logaritmo", {"logaritmando": 0.01}),
    ("logaritmo", {"logaritmando": 8, "base": 0.5}),
    ("funcao-racional", {"a": 2, "b": -4, "c": 1, "d": 3, "x": 7}),
    ("funcao-racional", {"a": 0, "b": 2, "c": 1, "d": 0}),
    ("divisao-de-polinomios", {"dividendo": [1, 5, 9], "divisor": [1, 2]}),
    ("divisao-de-polinomios", {"dividendo": [1, 0, 0, 0, -1], "divisor": [0, 1, 0, 1]}),
    ("raizes-de-polinomio", {"coeficientes": [1, -6, 11, -6]}),
    ("raizes-de-polinomio", {"coeficientes": [1, -3, 3, -1]}),
    ("raizes-de-polinomio", {"coeficientes": [1, 0, 0, -2]}),
    ("raizes-de-polinomio", {"coeficientes": [1, 0, 1]}),
    ("funcao-trigonometrica", {"funcao": "seno", "a": 2, "b": 3, "c": 2}),
    ("funcao-trigonometrica", {"funcao": "cosseno", "a": 1, "b": -2, "c": -3, "d": 1}),
]
PLANO = [
    ("geometria-analitica", {"xa": 3, "ya": 1, "xb": 9, "yb": 9}),
    ("geometria-analitica", {"xa": 2, "ya": 1, "xb": 2, "yb": 5}),
    ("distancia-ponto-reta", {"a": 3, "b": 4, "c": -5, "x0": 2, "y0": 6}),
    ("distancia-ponto-reta", {"a": 1, "b": 0, "c": -2, "x0": 2, "y0": 6}),
    ("posicao-de-retas", {"a1": 2, "b1": 1, "c1": -7, "a2": 1, "b2": -2, "c2": 4}),
    ("posicao-de-retas", {"a1": 1, "b1": 1, "c1": 0, "a2": 2, "b2": 2, "c2": -8}),
    ("posicao-de-retas", {"a1": 1, "b1": 1, "c1": -1, "a2": 2, "b2": 2, "c2": -2}),
    ("reta-por-um-ponto", {"a": 1, "b": 2, "c": -4, "x0": 2, "y0": 3}),
    ("reta-por-um-ponto", {"a": 1, "b": 2, "c": -8, "x0": 2, "y0": 3}),
    ("circunferencia", {"forma": "centro", "xc": 2, "yc": 3, "raio": 5}),
    ("circunferencia", {"forma": "centro", "xc": 1000, "yc": 0, "raio": 1}),
    ("sistema-linear", {"coeficientes": [[1, 1], [2, -1]], "termos": [5, 1]}),
    ("sistema-linear", {"coeficientes": [[1, 1, 1], [1, -1, 0], [0, 0, 1]], "termos": [6, 0, 2]}),
    ("conicas", {"curva": "elipse", "a": 5, "b": 3}),
    ("conicas", {"curva": "elipse", "a": 2, "b": 6}),
    ("conicas", {"curva": "elipse", "a": 3, "b": 3}),
    ("conicas", {"curva": "hiperbole", "a": 4, "b": 3}),
    ("conicas", {"curva": "hiperbole", "a": 1, "b": 20}),
    ("conicas", {"curva": "hiperbole", "a": 20, "b": 1}),
    ("conicas", {"curva": "parabola", "p": 4}),
    ("conicas", {"curva": "parabola", "p": -3}),
    ("numeros-complexos", {"operacao": "soma", "a": 3, "b": 4, "c": 1, "d": 2}),
    ("numeros-complexos", {"operacao": "subtracao", "a": 1, "b": 1, "c": 1, "d": 1}),
    ("numeros-complexos", {"operacao": "multiplicacao", "a": 3, "b": 2, "c": 2, "d": 4}),
    ("numeros-complexos", {"operacao": "divisao", "a": 4, "b": 7, "c": 2, "d": 1}),
    ("forma-trigonometrica", {"a": 1, "b": 1}),
    ("forma-trigonometrica", {"a": 5, "b": 0}),
    ("forma-trigonometrica", {"a": 0, "b": -2}),
]
TODOS = CASOS + PLANO

ROTEIRO = """
const f = await import(process.argv.at(-1));
let texto = "";
for await (const parte of process.stdin) texto += parte;
console.log(JSON.stringify({
  rotas: f.ROTAS_DE_FUNCOES,
  graficos: JSON.parse(texto).map(([rota, corpo, valores]) => f.funcao(rota, corpo, valores)),
  semDesenho: f.funcao("sistema-linear", { coeficientes: [[1, 1, 1], [1, -1, 0], [0, 0, 1]], termos: [6, 0, 2] }, {}) === undefined,
  raizes: [[1, -6, 11, -6], [1, 0, 0, -2], [1, 0, 1], [1, -2, 1], [0, 2, -4], [1, 0, -5, 0, 4], [1, 0, 0, 0]].map(f.raizesReais),
  pi: [0, 1, -0.5, 1.5, 2 / 3, 0.123].map(f.emPi),
}));
"""


@pytest.fixture(scope="module")
def saida(tmp_path_factory):
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    pasta = tmp_path_factory.mktemp("web")
    for arquivo in WEB.glob("*.js"):
        shutil.copy(arquivo, pasta)
    (pasta / "package.json").write_text('{"type": "module"}')
    (pasta / "roteiro.js").write_text(ROTEIRO, encoding="utf-8")
    entrada = []
    for rota, corpo in TODOS:
        r = cliente.post(f"/matematica/{rota}", json=corpo)
        assert r.status_code == 200, (rota, corpo, r.json())
        entrada.append((rota, corpo, r.json()["valores"]))
    execucao = subprocess.run([node, pasta / "roteiro.js", (pasta / "funcoes.js").as_uri()], input=json.dumps(entrada), capture_output=True, text=True, timeout=30)
    assert execucao.returncode == 0, execucao.stderr
    return json.loads(execucao.stdout)


def grafico(saida, rota, **corpo):
    return saida["graficos"][TODOS.index((rota, corpo))]


def test_todas_as_funcoes_tem_caso(saida):
    # As rotas das outras matérias são testadas em test_graficos_<matéria>.py.
    matematica = {c["rota"] for m in json.loads((WEB / "calculos.json").read_text(encoding="utf-8")) if m["id"] == "matematica" for c in m["calculos"]}
    assert {rota for rota, _ in TODOS} == set(saida["rotas"]) & matematica


def test_curvas_e_pontos_dentro_da_janela(saida):
    for (rota, corpo), g in zip(CASOS, saida["graficos"]):
        (x0, x1), (y0, y1) = g["x"], g["y"]
        assert x0 < x1 and y0 < y1, (rota, corpo)
        for curva in g["curvas"]:
            for trecho in curva["trechos"]:
                assert all(None not in p for p in trecho), (rota, corpo)
                assert [p[0] for p in trecho] == sorted(p[0] for p in trecho), (rota, corpo)
        for p in g["pontos"]:
            assert x0 <= p["x"] <= x1 and y0 <= p["y"] <= y1, (rota, corpo, p)
            # Cada ponto marcado fica sobre a curva principal.
            perto = [b[1] if b[0] == a[0] else a[1] + (b[1] - a[1]) * (p["x"] - a[0]) / (b[0] - a[0])
                     for t in g["curvas"][0]["trechos"] for a, b in zip(t, t[1:]) if a[0] <= p["x"] <= b[0]]
            assert any(abs(v - p["y"]) < 0.02 * (y1 - y0) for v in perto), (rota, corpo, p)
        assert len(g["marcasX"]) >= 3 and len(g["marcasY"]) >= 2, (rota, corpo)


def test_plano_cartesiano(saida):
    graficos = dict(enumerate(saida["graficos"][len(CASOS):]))
    for i, (rota, corpo) in enumerate(PLANO):
        g = graficos[i]
        if g is None:
            assert rota == "sistema-linear" and len(corpo["termos"]) == 3
            continue
        (x0, x1), (y0, y1) = g["x"], g["y"]
        # A mesma escala nos dois eixos, para 90° parecer 90°.
        assert (x1 - x0) / (y1 - y0) == pytest.approx(1.6), (rota, corpo)
        folga = (x1 - x0) * 1e-6
        for curva in g["curvas"]:
            assert curva["trechos"], (rota, corpo, curva["nome"])
            for x, y in (p for t in curva["trechos"] for p in t):
                assert x0 - folga <= x <= x1 + folga and y0 - folga <= y <= y1 + folga, (rota, corpo)
        for p in g["pontos"]:
            assert x0 < p["x"] < x1 and y0 < p["y"] < y1, (rota, corpo)
        assert len(g["marcasX"]) >= 3 and len(g["marcasY"]) >= 2, (rota, corpo)
    assert saida["semDesenho"]


def test_pontos_do_plano(saida):
    def pontos(rota, **corpo):
        return {p["nome"]: (round(p["x"], 6), round(p["y"], 6)) for p in grafico(saida, rota, **corpo)["pontos"]}

    assert pontos("geometria-analitica", xa=3, ya=1, xb=9, yb=9)["M"] == (6, 5)
    # O pé da perpendicular fica a 5 de P, a distância calculada pela API.
    assert pontos("distancia-ponto-reta", a=3, b=4, c=-5, x0=2, y0=6) == {"P": (2, 6), "F": (-1, 2)}
    assert pontos("posicao-de-retas", a1=2, b1=1, c1=-7, a2=1, b2=-2, c2=4) == {"P": (2, 3)}
    assert pontos("sistema-linear", coeficientes=[[1, 1], [2, -1]], termos=[5, 1]) == {"P": (2, 3)}
    assert "paralelas" in grafico(saida, "posicao-de-retas", a1=1, b1=1, c1=0, a2=2, b2=2, c2=-8)["notas"][0]
    assert "mesma reta" in grafico(saida, "posicao-de-retas", a1=1, b1=1, c1=-1, a2=2, b2=2, c2=-2)["notas"][0]


def test_conicas_e_complexos(saida):
    # Em toda a elipse, a soma das distâncias aos focos (±4; 0) é 2·a = 10; na hipérbole, a diferença é 2·a = 8.
    curva = grafico(saida, "conicas", curva="elipse", a=5, b=3)["curvas"][0]["trechos"][0]
    assert all(abs(hypot(x - 4, y) + hypot(x + 4, y) - 10) < 1e-9 for x, y in curva)
    ramos = grafico(saida, "conicas", curva="hiperbole", a=4, b=3)["curvas"][0]["trechos"]
    assert len(ramos) == 2 and all(abs(abs(hypot(x - 5, y) - hypot(x + 5, y)) - 8) < 1e-9 for r in ramos for x, y in r)
    # Na parábola, a distância ao foco (2; 0) é igual à distância à diretriz x = -2.
    curva = grafico(saida, "conicas", curva="parabola", p=4)["curvas"][0]["trechos"][0]
    assert all(abs(hypot(x - 2, y) - (x + 2)) < 1e-9 for x, y in curva)
    g = grafico(saida, "numeros-complexos", operacao="soma", a=3, b=4, c=1, d=2)
    assert [(p["nome"], p["x"], p["y"]) for p in g["pontos"]] == [("z + w", 4, 6), ("z", 3, 4), ("w", 1, 2)]
    assert len(grafico(saida, "forma-trigonometrica", a=5, b=0)["curvas"]) == 1


def test_solucao_das_inequacoes(saida):
    g = grafico(saida, "inequacao-primeiro-grau", a=-2, b=6, sinal="maior")
    assert g["solucao"] == [[g["x"][0], 3]] and g["pontos"][0]["vazado"]
    g = grafico(saida, "inequacao-segundo-grau", a=1, b=-5, c=6, sinal="maior_igual")
    assert g["solucao"] == [[g["x"][0], 2], [3, g["x"][1]]] and not g["pontos"][0]["vazado"]
    assert grafico(saida, "inequacao-segundo-grau", a=1, b=2, c=1, sinal="menor_igual")["notas"] == ["Só a raiz é solução."]
    assert grafico(saida, "inequacao-segundo-grau", a=1, b=0, c=1, sinal="menor")["notas"] == ["Nenhum x é solução."]


def test_racional_nao_atravessa_a_assintota(saida):
    g = grafico(saida, "funcao-racional", a=2, b=-4, c=1, d=3, x=7)
    esquerda, direita = g["curvas"][0]["trechos"]
    assert esquerda[-1][0] < -3 < direita[0][0]


def test_polinomios(saida):
    esperadas = [[1, 2, 3], [2 ** (1 / 3)], [], [1], [2], [-2, -1, 1, 2], [0]]
    for achadas, certas in zip(saida["raizes"], esperadas):
        assert achadas == pytest.approx(certas, abs=1e-6)
    g = grafico(saida, "raizes-de-polinomio", coeficientes=[1, -3, 3, -1])
    assert [(p["nome"], p["papeis"]) for p in g["pontos"]] == [("x₁", ["raiz tripla"])]
    assert "x ≈ 1,26" in grafico(saida, "raizes-de-polinomio", coeficientes=[1, 0, 0, -2])["notas"][0]
    g = grafico(saida, "divisao-de-polinomios", dividendo=[1, 5, 9], divisor=[1, 2])
    assert (g["pontos"][0]["x"], g["pontos"][0]["y"]) == (-2, 3) and len(g["curvas"]) == 3


def test_multiplos_de_pi(saida):
    assert saida["pi"] == ["0", "π", "−π/2", "3π/2", "2π/3", "0,12π"]
