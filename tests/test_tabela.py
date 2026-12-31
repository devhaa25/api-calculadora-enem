"""Tabela de pares (app/web/tabela.js), usada no node com uma página de mentira."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

WEB = Path(__file__).parent.parent / "app/web"
cliente = TestClient(app)
CATALOGO = json.loads((WEB / "calculos.json").read_text(encoding="utf-8"))
CALCULOS = {f"/{m['id']}/{c['rota']}": c for m in CATALOGO for c in m["calculos"]}
TABELAS = [(rota, campo) for rota, c in CALCULOS.items() for campo in c["campos"] if campo["tipo"] == "tabela"]
ROTAS = sorted({rota for rota, _ in TABELAS})

ROTEIRO = """
class No {
  constructor(tag) { Object.assign(this, { tag, atributos: {}, filhos: [], ouvintes: {}, value: "" }); }
  setAttribute(nome, valor) { this.atributos[nome] = String(valor); }
  removeAttribute(nome) { delete this.atributos[nome]; }
  append(...filhos) { filhos.forEach((f) => { if (f instanceof No) f.pai = this; }); this.filhos.push(...filhos); }
  replaceChildren(...filhos) { this.filhos = []; this.append(...filhos); }
  remove() { this.pai.filhos = this.pai.filhos.filter((f) => f !== this); }
  addEventListener(tipo, f) { this.ouvintes[tipo] = f; }
  emitir(tipo, dados = {}) { const e = { parado: false, preventDefault() { this.parado = true; }, ...dados }; this.ouvintes[tipo](e); return e.parado; }
  focus() { document.activeElement = this; }
  select() {}
  setSelectionRange() {}
  todos(tag) { return this.filhos.flatMap((f) => (f instanceof No ? [...(f.tag === tag ? [f] : []), ...f.todos(tag)] : [])); }
}
globalThis.document = { createElement: (t) => new No(t) };
const { criarTabela, separarColagem } = await import(`${process.argv.at(-1)}/tabela.js`);
let texto = "";
for await (const parte of process.stdin) texto += parte;
const { casos, massa, centro } = JSON.parse(texto);

const celulas = (campo) => campo.el.todos("input");
const textos = (campo) => celulas(campo).map((e) => e.value);
const focada = (campo) => celulas(campo).indexOf(document.activeElement);
const botoes = (campo) => campo.el.todos("button").filter((b) => !b.hidden);
const aviso = (campo) => { const p = campo.el.todos("p")[0]; return p.hidden ? "" : p.textContent; };
const digitar = (entrada, valor) => { entrada.focus(); entrada.value = valor; entrada.emitir("input"); };
const tentar = (campo) => { try { return { lido: campo.ler() }; } catch (e) { return { erro: e.message, onde: celulas(campo).indexOf(e.entrada) }; } };
const nova = (valores = {}) => { const campo = criarTabela(massa); campo.escrever(valores); return campo; };

const s = {};
s.idaEVolta = casos.map(([def, exemplo]) => { const c = criarTabela(def); c.escrever(exemplo); return c.ler(); });
s.rotulos = casos.map(([def, exemplo]) => { const c = criarTabela(def); c.escrever(exemplo); return celulas(c).map((e) => e.atributos["aria-label"]); });
let t = nova();
s.vazia = { textos: textos(t), botoes: botoes(t).map((b) => b.filhos[0]), tentativa: tentar(t) };
digitar(celulas(t)[0], "35; 37; 40");
s.colada = { textos: textos(t), foco: focada(t), tentativa: tentar(t), botoes: botoes(t).length };
s.enter = [0, 2, 4, 1, 3, 5].map((i) => { celulas(t)[i].focus(); return [celulas(t)[i].emitir("keydown", { key: "Enter" }), focada(t)]; });
digitar(celulas(t)[1], "50 30 20");
celulas(t)[5].focus();
s.enterNoFim = celulas(t)[5].emitir("keydown", { key: "Enter" });
s.seta = [celulas(t)[5].emitir("keydown", { key: "ArrowUp" }), focada(t)];
s.cheia = tentar(t);
botoes(t)[1].emitir("click");
s.removida = { ...tentar(t), botoes: botoes(t).length, foco: focada(t) };
botoes(t).at(-1).emitir("click");
s.linhaAMais = tentar(t);
t = nova({ massas: [1, 2, 3], abundancias: [10, 20, 70] });
celulas(t)[2].value = celulas(t)[3].value = "";
s.buraco = tentar(t);
t = nova();
digitar(celulas(t)[0], "abc");
s.invalida = { ...tentar(t), aviso: aviso(t), marcada: celulas(t)[0].atributos["aria-invalid"] };
digitar(celulas(t)[0], "2 * 10^-5");
s.semSeparar = textos(t);
digitar(celulas(t)[0], Array.from({ length: 12 }, (_, i) => i + 1).join(";"));
s.demais = { quantas: celulas(t).length, aviso: aviso(t), adicionar: botoes(t).some((b) => b.filhos[0].startsWith("+")) };
t = nova();
s.planilha = [celulas(t)[0].emitir("paste", { clipboardData: { getData: () => "24\\t78,99\\r\\n25\\t10\\r\\n26\\t11,01\\r\\n" } }), t.ler()];
s.colagens = [separarColagem("35, 37", "numero"), separarColagem("35;", "numero"), separarColagem("1 / 2", "numero"), separarColagem("-1 -2,5", "numero"), separarColagem("C, H; O", "texto")];
const corpos = (valores) => { const c = criarTabela(centro); c.escrever(valores); return tentar(c); };
s.opcional = [corpos({ massas: [1, 3], xs: [0, 4] }), corpos({ massas: [1, 3], xs: [0, 4], ys: [0, 2] }), corpos({ massas: [1, 3], xs: [0, 4], ys: [0] })];
console.log(JSON.stringify(s));
"""


@pytest.fixture(scope="module")
def saida(tmp_path_factory):
    if not shutil.which("node"):
        pytest.skip("node não está instalado")
    pasta = tmp_path_factory.mktemp("web")
    for arquivo in ("tabela.js", "numeros.js"):
        shutil.copy(WEB / arquivo, pasta)
    (pasta / "package.json").write_text('{"type": "module"}')
    (pasta / "roteiro.js").write_text(ROTEIRO, encoding="utf-8")
    entrada = json.dumps({
        "casos": [(campo, CALCULOS[rota]["exemplo"]) for rota, campo in TABELAS],
        "massa": CALCULOS["/quimica/massa-atomica"]["campos"][0],
        "centro": CALCULOS["/fisica/centro-de-massa"]["campos"][0],
    })
    execucao = subprocess.run([shutil.which("node"), pasta / "roteiro.js", pasta.as_uri()], input=entrada, capture_output=True, encoding="utf-8", timeout=60)
    assert execucao.returncode == 0, execucao.stderr
    return json.loads(execucao.stdout)


def test_topicos_com_tabela():
    esperadas = {"massa-atomica", "mistura-de-solucoes", "lei-da-velocidade", "lei-de-hess", "energia-de-ligacao", "formula-minima"}
    assert {f"/quimica/{r}" for r in esperadas} <= set(ROTAS)
    assert sum(rota == "/quimica/energia-de-ligacao" for rota, _ in TABELAS) == 2


@pytest.mark.parametrize("rota, campo", TABELAS, ids=[f"{r}-{c['rotulo']}" for r, c in TABELAS])
def test_definicao_da_tabela(rota, campo):
    assert "nome" not in campo and len(campo["nomes"]) == len(campo["colunas"]) >= 2
    assert all(c["tipo"] in ("numero", "texto") and c["rotulo"] for c in campo["colunas"])
    assert 1 <= campo["minimo"] < campo["maximo"] <= 20 and campo["item"] and campo["rotulo"]


def test_tabela_envia_o_mesmo_que_o_exemplo(saida):
    """O que a tabela lê do exemplo é o que a API recebe, com a resposta de sempre."""
    corpos = {}
    for (rota, _), lido in zip(TABELAS, saida["idaEVolta"]):
        corpos.setdefault(rota, dict(CALCULOS[rota]["exemplo"])).update(lido)
    for rota, corpo in corpos.items():
        assert corpo == CALCULOS[rota]["exemplo"], rota
        assert cliente.post(rota, json=corpo).status_code == 200, rota


def test_nome_de_cada_celula(saida):
    todos = dict(zip([campo["rotulo"] for _, campo in TABELAS], saida["rotulos"]))
    assert todos["Isótopos"][:3] == ["Massa (u), isótopo 1", "Abundância (%), isótopo 1", "Massa (u), isótopo 2"]
    assert todos["Reagentes"][2] == "Concentração (mol/L), reagente B"
    assert all(len(set(rotulos)) == len(rotulos) for rotulos in todos.values())


def test_tabela_vazia_pede_a_primeira_celula(saida):
    vazia = saida["vazia"]
    # Com o mínimo de linhas, não há o que remover.
    assert vazia["textos"] == [""] * 4 and vazia["botoes"] == ["+ Adicionar isótopo"]
    assert vazia["tentativa"] == {"erro": "Preencha: Massa, linha 1.", "onde": 0}


def test_colar_preenche_para_baixo(saida):
    colada = saida["colada"]
    assert colada["textos"] == ["35", "", "37", "", "40", ""] and colada["foco"] == 4
    assert colada["tentativa"] == {"erro": "Preencha: Abundância, linha 1.", "onde": 1}
    assert colada["botoes"] == 4  # um × por linha e o de adicionar
    assert saida["planilha"] == [True, {"massas": [24, 25, 26], "abundancias": [78.99, 10, 11.01]}]
    assert saida["colagens"] == [["35", "37"], ["35", ""], ["1 / 2"], ["-1", "-2,5"], ["C", "H", "O"]]
    assert saida["semSeparar"][0] == "2 * 10^-5"


def test_enter_e_setas(saida):
    # Para baixo na coluna; no fim dela, para a primeira célula vazia.
    assert saida["enter"] == [[True, 2], [True, 4], [True, 1], [True, 3], [True, 5], [True, 1]]
    assert saida["enterNoFim"] is False  # o formulário é enviado
    assert saida["seta"] == [True, 3]


def test_adicionar_e_remover(saida):
    assert saida["cheia"] == {"lido": {"massas": [35, 37, 40], "abundancias": [50, 30, 20]}}
    assert saida["removida"] == {"lido": {"massas": [35, 40], "abundancias": [50, 20]}, "botoes": 1, "foco": 2}
    # Uma linha vazia no fim não atrapalha; uma no meio mudaria o número das outras.
    assert saida["linhaAMais"] == {"lido": saida["removida"]["lido"]}
    assert saida["buraco"] == {"erro": "Preencha: Massa, linha 2.", "onde": 2}


def test_erros_e_limite(saida):
    invalida = saida["invalida"]
    assert invalida["erro"] == invalida["aviso"] and invalida["erro"].startswith("Massa, linha 1: Número inválido.")
    assert invalida["marcada"] == "true" and invalida["onde"] == 0
    assert saida["demais"] == {"quantas": 20, "aviso": "Cabem até 10 linhas. Os outros valores ficaram de fora.", "adicionar": False}


def test_coluna_opcional(saida):
    sem_y, com_y, faltando = saida["opcional"]
    assert sem_y["lido"] == {"massas": [1, 3], "xs": [0, 4]}
    assert com_y["lido"]["ys"] == [0, 2]
    # Começou a preencher a coluna: as outras células dela são pedidas.
    assert faltando["erro"].startswith("Preencha: y, linha 2")
