"""Contas dos gráficos em SVG, que rodam só no navegador."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)
WEB = Path(__file__).parent.parent / "app/web"
CATALOGO = json.loads((WEB / "calculos.json").read_text(encoding="utf-8"))

EQUACOES = [(1, -5, 6), (1, -4, 4), (1, 2, 5), (-1, 0, 4), (2, 0, 0), (1, -3, 0), (-0.5, 3, 200), (1e-6, 5, -1e9), (1e6, -1, 1e-6)]
MEDIDAS = {"lado": 3, "base": 10, "base_menor": 6, "altura": 4, "diagonal_maior": 8, "diagonal_menor": 5, "raio": 3,
           "raio_menor": 1, "angulo": 60, "a": 3, "b": 4, "c": 4.5, "d": 6, "h": 5, "m": 1.8, "n": 3.2, "lados": [3, 4, 5], "angulos": [36.87, 53.13, 90], "comprimento": 5, "largura": 2}

ROTEIRO = """
const d = await import(process.argv.at(-1));
const { arredondar, arredondarFim } = await import(new URL("arredondar.js", process.argv.at(-1)));
let texto = "";
for await (const parte of process.stdin) texto += parte;
const { equacoes, figuras, medidas } = JSON.parse(texto);
const desenhar = (f, m) => { const r = d.figura(f, m); return { fora: r.foraDeEscala, limites: d.limites(r.partes), textos: r.partes.filter((p) => p.texto).map((p) => p.texto) }; };
console.log(JSON.stringify({
  parabolas: equacoes.map(([e, v]) => d.parabola(e, v)),
  figuras: figuras.map((f) => desenhar(f, f === "poligono" ? { ...medidas, n: 8 } : medidas)),
  longas: [["retangulo", { base: 100, altura: 1 }], ["cone", { raio: 1, altura: 1000 }], ["trapezio", { base: 10, base_menor: 1e-9, altura: 5 }]].map((c) => desenhar(...c)),
  regioes: [2, 3, 4].map((n) => { const g = d.diagrama(n); return Object.entries(g.lugares).map(([r, l]) => [r, [-1, 0, 1].map((k) => d.conjuntosDoPonto(g.formas, l.x + (k * l.largura) / 2.4, l.y))]); }),
  linhasDaEstatistica: [d.graficoDeLinhas([[1, 1], [3, 4], [5, 1], [7, 2]], 4), d.graficoDeLinhas([[5, 3]], 5), d.graficoDeLinhas([[1, 2], [2, 1], [1000, 1]], 251)],
  conjuntos: [[4, 5, 6], [0.5, 1], []].map(d.escreverConjunto),
  arredondados: ["37,6991 u³", "5,5", "0,0036 J", "0,001234", "2,04082·10^-5", "9,9995·10^-6", "0,999", "R$ 1.268,24", "12π"].map(arredondar),
  passos: ["a = 10·0,866025 = 8,66025", "sen = 0,866025·2", "x = 1,23456·10^5 m", "A = 45π u² ≈ 141,372 u²"].map(arredondarFim),
  numeros: [0, -2.5, 1 / 3, 1e12, 0.00001].map(d.rotular),
  linhas: [d.distribuir(["1", "2", "3"], 118, 7), d.distribuir(Array.from({ length: 60 }, (_, i) => String(i + 1)), 88, 7), d.distribuir([], 88, 7)],
}));
"""


def figuras(rota):
    calculo = next(c for m in CATALOGO for c in m["calculos"] if c["rota"] == rota)
    return [valor for valor, _ in calculo["campos"][0]["opcoes"]]


FIGURAS = figuras("geometria-plana") + ["poligono", "setor", "triangulo_retangulo", "triangulo_qualquer", "tales"] + figuras("geometria-espacial")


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
    equacoes = []
    for a, b, c in EQUACOES:
        corpo = {"a": a, "b": b, "c": c}
        equacoes.append((corpo, cliente.post("/matematica/segundo-grau", json=corpo).json()["valores"]))
    execucao = subprocess.run(
        [node, str(pasta / "roteiro.js"), (pasta / "desenhos.js").as_uri()],
        input=json.dumps({"equacoes": equacoes, "figuras": FIGURAS, "medidas": MEDIDAS}), capture_output=True, encoding="utf-8", timeout=30,
    )
    assert execucao.returncode == 0, execucao.stderr
    return json.loads(execucao.stdout) | {"equacoes": equacoes}


@pytest.mark.parametrize("indice", range(len(EQUACOES)), ids=[str(e) for e in EQUACOES])
def test_parabola_mostra_todos_os_pontos(saida, indice):
    g, (corpo, valores) = saida["parabolas"][indice], saida["equacoes"][indice]
    for p in g["pontos"]:
        assert g["x"][0] <= p["x"] <= g["x"][1] and g["y"][0] <= p["y"] <= g["y"][1]
        # Cada ponto está na curva; a folga é proporcional à altura do gráfico.
        y = corpo["a"] * p["x"] ** 2 + corpo["b"] * p["x"] + corpo["c"]
        assert abs(y - p["y"]) <= (g["y"][1] - g["y"][0]) * 1e-6
    assert g["y"][0] <= 0 <= g["y"][1]
    assert sum(bool(p.get("corte")) for p in g["pontos"]) == 1
    assert len([p for p in g["pontos"] if p["tipo"] == "raiz" or p.get("tambem") == "raiz"]) == len(valores["raizes"])
    assert 3 <= len(g["marcasX"]) <= 8 and 2 <= len(g["marcasY"]) <= 8


def test_curva_de_bezier_passa_pelo_vertice(saida):
    for g, (_, valores) in zip(saida["parabolas"], saida["equacoes"]):
        (_, y0), (xc, yc), (_, y1) = g["curva"]
        assert xc == valores["vertice"][0]
        # No meio da curva de Bézier: (P0 + 2·P1 + P2) / 4.
        assert (y0 + 2 * yc + y1) / 4 == pytest.approx(valores["vertice"][1], abs=(g["y"][1] - g["y"][0]) * 1e-6)


@pytest.mark.parametrize("indice", range(len(FIGURAS)), ids=FIGURAS)
def test_toda_figura_tem_desenho_com_as_medidas(saida, indice):
    desenho = saida["figuras"][indice]
    assert not desenho["fora"]
    for inicio, fim in desenho["limites"].values():
        assert fim > inicio
    assert desenho["textos"] and all(any(c.isdigit() for c in t) for t in desenho["textos"] if len(t) > 1)


def test_triangulos_e_tales_usam_os_valores_da_api():
    casos = [("triangulo-retangulo", {"a": 3, "b": 4}, {"a", "b", "h", "angulo", "altura", "m", "n"}),
             ("teorema-de-tales", {"a": 4, "b": 6, "c": 10}, {"a", "b", "c", "d"}),
             ("lei-dos-cossenos", {"a": 5, "b": 8, "angulo_c": 60}, {"lados", "angulos"}),
             ("lei-dos-senos", {"a": 10, "b": 16, "angulo_a": 30}, {"lados", "angulos", "segunda_solucao"})]
    for rota, corpo, esperados in casos:
        assert esperados <= set(cliente.post(f"/matematica/{rota}", json=corpo).json()["valores"]), rota


def test_retangulo_mantem_a_proporcao(saida):
    limites = saida["figuras"][FIGURAS.index("retangulo")]["limites"]
    largura, altura = (fim - inicio for inicio, fim in (limites["x"], limites["y"]))
    assert largura / altura == pytest.approx(10 / 4)


def test_medidas_muito_diferentes_ficam_fora_de_escala(saida):
    retangulo, cone, trapezio = saida["longas"]
    assert retangulo["fora"] and cone["fora"] and not trapezio["fora"]
    assert "altura 1" in retangulo["textos"]


@pytest.mark.parametrize("quantos", [2, 3, 4])
def test_cada_texto_fica_na_sua_regiao(saida, quantos):
    regioes = saida["regioes"][quantos - 2]
    assert len(regioes) == 2**quantos - 1
    # O começo, o meio e o fim do texto caem na região certa.
    for nome, pontos in regioes:
        assert pontos == [nome] * 3, nome


def test_numeros_e_elementos(saida):
    assert saida["conjuntos"] == ["{4, 5, 6}", "{0,5; 1}", "∅"]
    assert saida["numeros"] == ["0", "−2,5", "0,333333", "1·10¹²", "1·10⁻⁵"]
    poucos, muitos, nenhum = saida["linhas"]
    assert poucos == ["1\u00a0\u00a0\u00a02\u00a0\u00a0\u00a03"] and nenhum == []
    mostrados = [e for linha in muitos[:-1] for e in linha.split()]
    assert len(muitos) <= 7 and muitos[-1] == f"+ {60 - len(mostrados)}"


def test_grafico_de_linhas(saida):
    normal, unico, distante = saida["linhasDaEstatistica"]
    assert [c["x"] for c in normal["pontos"]] == [1, 3, 5, 7] and normal["media"] == 4
    assert normal["marcas"] == [1, 2, 3, 4]
    assert unico["x"][0] < 5 < unico["x"][1]
    # Com um valor muito distante, os pontos ficam em espaços iguais e a média não é marcada.
    assert [c["x"] for c in distante["pontos"]] == [0, 1, 2] and "media" not in distante


def test_arredondamento(saida):
    assert [(r["texto"], r["mudou"]) for r in saida["arredondados"]] == [
        ("37,7 u³", True), ("5,5", False), ("0,0036 J", False), ("0,0012", True), ("2,04·10^-5", True), ("1·10^-5", True), ("1", True), ("R$ 1.268,24", False), ("12π", False),
    ]
    # O fator da conta mantém os algarismos; só o valor final é arredondado.
    assert saida["passos"] == ["a = 10·0,866025 = 8,66", "sen = 0,866025·2", "x = 1,23·10^5 m", "A = 45π u² ≈ 141,37 u²"]


@pytest.mark.parametrize("arquivo", ["desenhos.js", "graficos.js"])
def test_arquivos_servidos(arquivo):
    assert cliente.get(f"/{arquivo}").status_code == 200
