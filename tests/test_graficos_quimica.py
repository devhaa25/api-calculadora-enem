"""Desenhos de Química (app/web/graficos_quimica.js), feitos no node com uma página de mentira."""

import json
import re
import shutil
import subprocess
from itertools import combinations
from math import hypot
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.quimica.formula import contar_atomos

WEB = Path(__file__).parent.parent / "app/web"
cliente = TestClient(app)
CATALOGO = json.loads((WEB / "calculos.json").read_text(encoding="utf-8"))
QUIMICA = {c["rota"]: c for m in CATALOGO if m["id"] == "quimica" for c in m["calculos"]}

H2O = {"equacao": "H2 + O2 -> H2O"}
EXTRAS = [
    ("particulas-do-atomo", {"elemento": "H", "massa": 1, "carga": 1}),
    ("distribuicao-eletronica", {"elemento": "Og"}),
    ("distribuicao-eletronica", {"elemento": "H"}),
    ("massa-atomica", {"massas": [24, 25, 26], "abundancias": [78.99, 10, 11.01]}),
    ("massa-atomica", {"massas": [1, 2], "abundancias": [100, 0]}),
    ("clapeyron", {"p": 1e6, "v": 1e-3, "t": 1e9}),
    ("mistura-de-gases", {"quantidades": [1e-3, 1e6], "pressao": 1e9}),
    ("massa-molar", {"formula": "Fe4(Fe(CN)6)3"}),
    ("estequiometria", {**H2O, "conhecidos": [{"substancia": "H2", "quantidade": 2, "unidade": "mol"}, {"substancia": "O2", "quantidade": 1, "unidade": "mol"}], "alvo": "H2O"}),
    ("formula-ionica", {"cation": "Ba", "anion": "PO4"}),
    ("formula-ionica", {"cation": "Al", "anion": "PO4"}),
    ("solubilidade", {"coeficiente": 36, "agua": 200, "soluto": 50}),
    ("solubilidade", {"coeficiente": 36, "agua": 200, "soluto": 72}),
    ("solubilidade", {"coeficiente": 36, "agua": 200, "soluto": 1e12}),
    ("diluicao", {"c1": 1e6, "v1": 1, "v2": 1e6}),
    ("diluicao", {"c1": 2, "v1": 100, "v2": 100}),
    ("mistura-de-solucoes", {"concentracoes": [0, 0], "volumes": [1, 1]}),
    ("titulacao", {"ca": 0.1, "va": 20, "cb": 0.2}),
    ("titulacao", {"ca": 1e-4, "va": 1000, "cb": 5}),
    ("termoquimica", {"equacao": "N2 + O2 -> NO", "entalpias": [0, 0, 90]}),
    ("termoquimica", {**H2O, "entalpias": [0, 0, 0]}),
    ("termoquimica", {**H2O, "entalpias": [0, 1e12, -1e12]}),
    ("energia-de-ligacao", {"quantidades_rompidas": [1], "energias_rompidas": [1], "quantidades_formadas": [9], "energias_formadas": [999]}),
    ("energia-de-ligacao", {"quantidades_rompidas": [2], "energias_rompidas": [500], "quantidades_formadas": [1], "energias_formadas": [300]}),
    ("energia-de-ligacao", {"quantidades_rompidas": [1], "energias_rompidas": [500], "quantidades_formadas": [1], "energias_formadas": [500]}),
    ("lei-de-hess", {"entalpias": [100, 1, -101, 300, -20], "fatores": [1, 1, 1, 1, 1]}),
    ("lei-de-hess", {"entalpias": [5, 5], "fatores": [1, -1]}),
    ("pilha", {"especie1": "Eletrodo de hidrogênio padrão", "potencial1": 0, "especie2": "Ag", "potencial2": 123456.789}),
    ("meia-vida", {"inicial": 1e-9, "tempo": 1, "meia_vida": 5730}),
    ("meia-vida", {"inicial": 1e9, "tempo": 5e4, "meia_vida": 1e2}),
    ("emissoes-radioativas", {"elemento": "U", "massa": 238, "alfas": 1}),
    ("emissoes-radioativas", {"elemento": "C", "massa": 14, "betas": 1}),
    ("emissoes-radioativas", {"elemento": "U", "massa": 238, "elemento_final": "Pb", "massa_final": 206}),
    ("lei-da-velocidade", {"k": 1, "concentracoes": [3], "ordens": [0]}),
    ("lei-da-velocidade", {"k": 1e-9, "concentracoes": [1e6], "ordens": [5]}),
    ("energia-de-ativacao", {"reagentes": 20, "complexo": 120, "produtos": 90}),
    ("energia-de-ativacao", {"reagentes": 50, "complexo": 51, "produtos": 50}),
    ("energia-de-ativacao", {"reagentes": -1e12, "complexo": 1e12, "produtos": 1, "com_catalisador": 2}),
    ("energia-de-ativacao", {"reagentes": 50, "complexo": 120, "produtos": 20, "com_catalisador": 51}),
    ("ph", {"ph": 0}), ("ph", {"ph": 14}), ("ph", {"h": 3e-7}),
    *[("compostos-organicos", {"funcao": f, "carbonos": 10}) for f, _ in QUIMICA["compostos-organicos"]["campos"][0]["opcoes"]],
    ("compostos-organicos", {"funcao": "cicloalcano", "carbonos": 3}),
    ("combustiveis", {"formula1": "H2", "entalpia1": -286, "formula2": "CH4", "entalpia2": 890}),
]
SEM_DESENHO = [
    ("distribuicao-eletronica", {"elemento": "H", "carga": 1}),
    ("combustiveis", {"formula1": "CH4", "entalpia1": 890}),
    ("estequiometria", {**H2O, "conhecidos": [{"substancia": "H2", "quantidade": 2, "unidade": "mol"}], "alvo": "H2O"}),
    ("lei-de-hess", {"entalpias": [1] * 7, "fatores": [1] * 7}),
    ("titulacao", {"ca": 1e-9, "va": 20, "cb": 1e-9}),
    ("titulacao", {"ca": 1000, "va": 20, "cb": 1000}),
]
ESTRUTURAS = [(f, n) for f, minimo in [("alcano", 1), ("alceno", 2), ("alcino", 2), ("alcool", 1), ("aldeido", 1), ("cetona", 3), ("acido", 1), ("amina", 1), ("amida", 1)] for n in range(minimo, 11)]

ROTEIRO = """
class No {
  constructor(tag) { this.tag = tag; this.atributos = {}; this.filhos = []; this.className = ""; this.classList = { add: (c) => { this.className += ` ${c}`; } }; }
  setAttribute(nome, valor) { this.atributos[nome] = String(valor); }
  append(...filhos) { this.filhos.push(...filhos); }
  get textContent() { return this.filhos.map((f) => f.textContent ?? String(f)).join(""); }
  toJSON() { return { tag: this.tag, classe: this.className, atributos: this.atributos, filhos: this.filhos }; }
}
let estreita = false;
globalThis.document = { createElement: (t) => new No(t), createElementNS: (_, t) => new No(t) };
globalThis.matchMedia = () => ({ matches: estreita });
const pasta = process.argv.at(-1);
const { desenharGrafico, desenharGenerico } = await import(`${pasta}/graficos.js`);
const { funcao } = await import(`${pasta}/funcoes.js`);
const q = await import(`${pasta}/graficos_quimica.js`);
const erros = [];
console.error = (e) => erros.push(String(e.stack ?? e));
let texto = "";
for await (const parte of process.stdin) texto += parte;
const { casos, estruturas } = JSON.parse(texto);
const nasDuas = (desenhar) => [false, true].map((e) => { estreita = e; return desenhar() ?? null; });
console.log(JSON.stringify({
  rotas: { funcoes: Object.keys(q.FUNCOES), desenhos: Object.keys(q.DESENHOS), genericos: Object.keys(q.GENERICOS) },
  figuras: casos.map(([rota, corpo, valores]) => nasDuas(() => desenharGrafico(rota, corpo, valores))),
  graficos: casos.map(([rota, corpo, valores]) => (q.FUNCOES[rota] ? funcao(rota, corpo, valores) ?? null : null)),
  genericos: Object.keys(q.GENERICOS).map((rota) => nasDuas(() => desenharGenerico(rota))),
  estruturas: estruturas.map(([f, n]) => q.estrutura(f, n)),
  ph: [0, 10, 20, 40].map((v) => q.phDaTitulacao(0.1, 20, 0.1, v)),
  hess: q.caminhoDeHess([-394, -572, 891]),
  niveis: [q.alturasDosNiveis([-75, -966], 0, 100), q.alturasDosNiveis([5, 5], 0, 100), q.alturasDosNiveis([0, 50, -50], 0, 100)],
  diluicao: [q.alturasDaDiluicao(100, 400, 140), q.alturasDaDiluicao(1, 1000, 100)],
  camadas: q.camadasDoAtomo({ K: 2, L: 8, M: 18, N: 32, O: 32, P: 18, Q: 8 }, 150),
  erros,
}));
"""


def exemplos_da_tela():
    for rota, calculo in QUIMICA.items():
        yield rota, calculo["exemplo"]
        for exemplo in calculo.get("exemplos", {"opcoes": {}})["opcoes"].values():
            yield rota, exemplo


def preparar():
    """Cada caso com a resposta da API."""
    casos = []
    for rota, corpo in [*exemplos_da_tela(), *EXTRAS, *SEM_DESENHO]:
        r = cliente.post(f"/quimica/{rota}", json=corpo)
        assert r.status_code == 200, (rota, corpo, r.text)
        casos.append((rota, corpo, r.json()["valores"]))
    return casos


def desenhar(pasta, casos):
    for arquivo in WEB.glob("*.js"):
        shutil.copy(arquivo, pasta)
    (pasta / "package.json").write_text('{"type": "module"}')
    (pasta / "roteiro.js").write_text(ROTEIRO, encoding="utf-8")
    entrada = json.dumps({"casos": casos, "estruturas": ESTRUTURAS})
    execucao = subprocess.run([shutil.which("node"), pasta / "roteiro.js", pasta.as_uri()], input=entrada, capture_output=True, encoding="utf-8", timeout=60)
    assert execucao.returncode == 0, execucao.stderr
    return json.loads(execucao.stdout)


@pytest.fixture(scope="module")
def saida(tmp_path_factory):
    if not shutil.which("node"):
        pytest.skip("node não está instalado")
    casos = preparar()
    return desenhar(tmp_path_factory.mktemp("web"), casos) | {"casos": casos}


def nos(no, grupo=""):
    """Percorre o desenho; cada nó vem com as classes dos grupos em volta."""
    if isinstance(no, dict):
        yield no, grupo
        for filho in no["filhos"]:
            yield from nos(filho, f"{grupo} {no['atributos'].get('class', '')}")


def imagens(figura):
    return [no for no, _ in nos(figura) if no["tag"] == "svg" and no["atributos"].get("role") == "img"]


def caixas(imagem):
    """O retângulo aproximado de cada texto: (texto, x0, y0, x1, y1)."""
    lista = []
    for no, grupo in nos(imagem):
        if no["tag"] != "text":
            continue
        classe = no["atributos"].get("class", "")
        letra = 17 if classe == "nome" else 16 if classe == "atomo" else 13 if "camada" in classe or "numeros" in grupo else 15
        texto = "".join(no["filhos"])
        largura = letra * 0.55 * len(texto)
        x, y = float(no["atributos"]["x"]), float(no["atributos"]["y"])
        estilo = no["atributos"].get("style", "")
        inicio = x if "start" in estilo else x - largura if "end" in estilo else x - largura / 2
        lista.append((texto, inicio, y - 0.72 * letra, inicio + largura, y))
    return lista


def todas(saida):
    for (rota, corpo, _), figuras in zip(saida["casos"], saida["figuras"]):
        for estreita, figura in enumerate(figuras):
            if figura:
                yield (rota, corpo, "celular" if estreita else "computador"), figura
    for rota, figuras in zip(saida["rotas"]["genericos"], saida["genericos"]):
        for figura in figuras:
            yield (rota, "genérico", ""), figura


def test_nenhum_desenho_falha(saida):
    assert saida["erros"] == []
    com_desenho = set(saida["rotas"]["funcoes"]) | set(saida["rotas"]["desenhos"])
    assert com_desenho <= set(QUIMICA)
    for (rota, corpo, _), figuras in zip(saida["casos"], saida["figuras"]):
        esperado = rota in com_desenho and (rota, corpo) not in SEM_DESENHO
        assert bool(figuras[0]) == esperado, (rota, corpo)


def test_sem_valores_invalidos(saida):
    for caso, figura in todas(saida):
        assert not re.search(r"NaN|undefined|Infinity|null", json.dumps(figura, ensure_ascii=False)), caso


def test_textos_dentro_do_quadro(saida):
    for caso, figura in todas(saida):
        for imagem in imagens(figura):
            _, _, largura, altura = map(float, imagem["atributos"]["viewBox"].split())
            for texto, x0, y0, x1, y1 in caixas(imagem):
                assert x0 >= -1 and y0 >= -1 and x1 <= largura + 1 and y1 <= altura + 1, (caso, texto, x0, y0, x1, y1)


def test_textos_nao_se_sobrepoem(saida):
    for caso, figura in todas(saida):
        for imagem in imagens(figura):
            for a, b in combinations(caixas(imagem), 2):
                assert a[3] <= b[1] or b[3] <= a[1] or a[4] <= b[2] or b[4] <= a[2], (caso, a, b)


def test_legendas(saida):
    for caso, figura in todas(saida):
        legendas = [no for no, _ in nos(figura) if no["tag"] == "figcaption"]
        assert legendas and all(legenda["filhos"] for legenda in legendas), caso


@pytest.mark.parametrize("indice", range(len(ESTRUTURAS)), ids=[f"{f}-{n}" for f, n in ESTRUTURAS])
def test_estrutura_respeita_valencias_e_formula(saida, indice):
    funcao, carbonos = ESTRUTURAS[indice]
    cadeia, ordens = saida["estruturas"][indice].values()
    contagem = {}
    for i, atomo in enumerate(cadeia):
        vizinhos = [atomo[lado] for lado in ("cima", "baixo") if lado in atomo]
        ligacoes = sum(ordens[max(0, i - 1):i + 1] if i else ordens[:1]) + sum(v["ordem"] for v in vizinhos)
        assert ligacoes == {"C": 4, "N": 3, "O": 2, "H": 1}[atomo["s"]], (atomo, i)
        for simbolo in [atomo["s"], *(v["s"] for v in vizinhos)]:
            contagem[simbolo] = contagem.get(simbolo, 0) + 1
    r = cliente.post("/quimica/compostos-organicos", json={"funcao": funcao, "carbonos": carbonos}).json()
    assert contagem == contar_atomos(r["valores"]["formula"])


def grafico(saida, rota, **corpo):
    return next(g for (r, c, _), g in zip(saida["casos"], saida["graficos"]) if (r, c) == (rota, corpo))


def test_curvas_e_pontos_dentro_da_janela(saida):
    for (rota, corpo, _), g in zip(saida["casos"], saida["graficos"]):
        if g is None:
            continue
        (x0, x1), (y0, y1) = g["x"], g["y"]
        assert x0 < x1 and y0 < y1, (rota, corpo)
        assert all(x0 <= p["x"] <= x1 and y0 <= p["y"] <= y1 for p in g["pontos"]), (rota, corpo)
        assert all(None not in p for c in g["curvas"] for t in c["trechos"] for p in t), (rota, corpo)


def test_titulacao(saida):
    # 20 mL de HCl 0,1 mol/L com NaOH 0,1 mol/L: pH 1 no início, 7 na equivalência.
    inicio, meio, equivalencia, depois = saida["ph"]
    assert (inicio, equivalencia) == pytest.approx((1, 7))
    assert meio == pytest.approx(1.477, abs=1e-3)  # sobra 1 mmol em 30 mL
    assert depois == pytest.approx(12.523, abs=1e-3)  # sobram 2 mmol de OH⁻ em 60 mL
    g = grafico(saida, "titulacao", va=20, x=2, cb=0.1, vb=40)
    alturas = [y for t in g["curvas"][0]["trechos"] for _, y in t]
    assert alturas == sorted(alturas)
    assert (g["pontos"][0]["x"], g["pontos"][0]["y"]) == (40, 7)


def test_curvas_conhecidas(saida):
    curva = grafico(saida, "meia-vida", inicial=80, tempo=15, meia_vida=5)["curvas"][0]["trechos"][0]
    assert curva[0] == [0, 80]
    assert all(y == pytest.approx(80 / 2 ** (x / 5)) for x, y in curva)
    g = grafico(saida, "clapeyron", p=2, v=41, t=500)
    # Longe do eixo, onde a curva não é cortada, P·V é constante.
    assert all(x * y == pytest.approx(82) for t in g["curvas"][0]["trechos"] for x, y in t if x > 20)
    g = grafico(saida, "lei-da-velocidade", k=2, concentracoes=[2, 3], ordens=[2, 1])
    assert [(p["x"], p["y"]) for p in g["pontos"]] == [(2, 24), (4, 96)]
    beta, alfa = (c["trechos"][0] for c in grafico(saida, "emissoes-radioativas", elemento="Th", massa=232, elemento_final="Pb", massa_final=208)["curvas"])
    assert alfa[0] == [90, 232] and alfa[-1] == [78, 208] and len(alfa) == 7
    assert beta[0] == [78, 208] and beta[-1] == [82, 208] and len(beta) == 5


def cores(figura):
    """As cores usadas em um desenho: cor-1 a cor-5, direto na forma ou no grupo em volta."""
    return {c for no, _ in nos(figura) for c in re.findall(r"cor-([1-5])", no["atributos"].get("class", ""))}


def test_no_maximo_tres_cores_por_desenho(saida):
    for caso, figura in todas(saida):
        for imagem in imagens(figura):
            assert len(cores(imagem)) <= 3, caso
            assert not any("cor-" in no["atributos"].get("class", "") for no, _ in nos(imagem) if no["tag"] == "text"), caso


def cores_do_exemplo(saida, rota):
    return cores(next(f[0] for (r, _, _), f in zip(saida["casos"], saida["figuras"]) if r == rota))


@pytest.mark.parametrize("rota, esperadas", [
    ("termoquimica", "12"), ("lei-de-hess", "12"), ("energia-de-ligacao", "12"), ("energia-de-ativacao", "123"),
    ("pilha", "123"), ("formula-ionica", "15"), ("particulas-do-atomo", "15"), ("distribuicao-eletronica", "15"),
    ("ph", "15"), ("hidrolise-de-sais", "15"), ("solubilidade", "12"), ("diluicao", "12"), ("mistura-de-solucoes", "123"),
    ("estequiometria", "15"), ("massa-atomica", "12"),
])
def test_codigo_de_cores(saida, rota, esperadas):
    """A mesma grandeza tem a mesma cor em toda a Química: o código está no topo de graficos_quimica.js."""
    assert cores_do_exemplo(saida, rota) == set(esperadas)


def test_contas_dos_desenhos(saida):
    assert saida["hess"] == [0, -394, -966, -75]
    assert saida["niveis"] == [[0, 100], [50, 50], [50, 0, 100]]
    assert saida["diluicao"][0] == {"antes": 35, "depois": 140, "foraDeEscala": False}
    assert saida["diluicao"][1] == {"antes": pytest.approx(14), "depois": 100, "foraDeEscala": True}
    assert [len(c["eletrons"]) for c in saida["camadas"]] == [2, 8, 18, 32, 32, 18, 8]
    for camada in saida["camadas"]:
        assert all(hypot(x, y) == pytest.approx(camada["r"]) for x, y in camada["eletrons"])
        # Os pontos, de raio 3,8, não se encostam.
        assert all(hypot(a[0] - b[0], a[1] - b[1]) > 7.6 for a, b in combinations(camada["eletrons"], 2))


def texto_da_figura(saida, rota):
    figura = next(f[0] for (r, _, _), f in zip(saida["casos"], saida["figuras"]) if r == rota)
    return " ".join(str(f) for no, _ in nos(figura) for f in no["filhos"] if isinstance(f, str))


def test_sentidos_e_sinais(saida):
    pilha = texto_da_figura(saida, "pilha")
    assert "ânodo (−)" in pilha and "cátodo (+)" in pilha and "do ânodo (Zn) para o cátodo (Cu)" in pilha
    assert "Os produtos ficam abaixo" in texto_da_figura(saida, "termoquimica")
    ligacoes = texto_da_figura(saida, "energia-de-ligacao")
    assert "Romper as ligações: +679 kJ. Formar as novas: −864 kJ." in ligacoes and "exotérmica" in ligacoes
