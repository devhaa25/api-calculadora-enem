"""Contas e desenhos de Genética (app/web/graficos_genetica.js), conferidos com node."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

WEB = Path(__file__).parent.parent / "app/web"
cliente = TestClient(app)
CALCULOS = {c["rota"]: c for m in json.loads((WEB / "calculos.json").read_text(encoding="utf-8")) if m["id"] == "genetica" for c in m["calculos"]}


def folhas(no):
    return [e for dentro in no["opcoes"].values() for e in folhas(dentro)] if isinstance(no, dict) and "opcoes" in no else [no]


# Os exemplos da tela, com todas as opções, e os casos extremos de cada desenho.
CASOS = [(rota, e) for rota, c in CALCULOS.items() for e in [c["exemplo"], *folhas(c.get("exemplos", {"opcoes": {}}))]] + [
    ("divisao-celular", {"cromossomos": 2, "tipo": "meiose"}),
    ("divisao-celular", {"cromossomos": 1000, "tipo": "meiose"}),
    ("chargaff", {"base": "G", "porcentagem": 0}),
    ("chargaff", {"base": "A", "porcentagem": 50, "total": 10**11}),
    ("chargaff", {"base": "A", "porcentagem": 18.123456}),
    ("sintese-proteica", {"sequencia": "AUG" * 100, "fita": "rnam"}),
    ("sintese-proteica", {"sequencia": "UAAGGG", "fita": "rnam"}),
    ("sintese-proteica", {"sequencia": "TACAA"}),
    ("pcr", {"ciclos": 1}),
    ("pcr", {"ciclos": 60, "iniciais": 10**9}),
    ("teste-de-paternidade", {"mae": [2, 5], "filho": [2, 5], "suposto_pai": [3]}),
    ("teste-de-paternidade", {"mae": [2, 5], "filho": [2, 4, 6], "suposto_pai": [7]}),
    ("teste-de-paternidade", {"mae": list(range(1, 21)), "filho": list(range(20, 40)), "suposto_pai": [123456.789 + i for i in range(20)]}),
    ("gametas", {"genotipo": "AABBCC"}),
    ("gametas", {"genotipo": "bB aA", "genotipo2": "AAbb"}),
    ("gametas", {"genotipo": "AaBbCcDdEE"}),
    ("gametas", {"genotipo": "AaBbCcDdEe"}),
    ("gametas", {"genotipo": "AaBbCcDdEeFfGgHhIiJj", "genotipo2": "AABbccDdEeFfGgHhIiJj"}),
    ("cruzamento", {"genotipo1": "AaBbCcDd", "genotipo2": "AaBbCcDd"}),
    ("cruzamento", {"genotipo1": "AA", "genotipo2": "aa"}),
    ("descendencia", {"chance": 0, "filhos": 5, "afetados": 0}),
    ("descendencia", {"chance": 1, "filhos": 5, "afetados": 5}),
    ("descendencia", {"chance": 1 / 3, "filhos": 20, "afetados": 7, "condicao": "ao_menos"}),
    ("descendencia", {"chance": 1e-5, "filhos": 20, "afetados": 3}),
    ("descendencia", {"chance": 0.25, "filhos": 20, "afetados": 0, "condicao": "ordem_definida", "sexo": "menina"}),
    ("dominancia-e-letais", {"genotipo1": "AA", "genotipo2": "aa", "tipo": "codominancia"}),
    ("tipos-sanguineos", {"mae": "AO", "pai": "BO"}),
    ("tipos-sanguineos", {"mae": "Ai", "pai": "Bi", "rh_mae": "Rr", "rh_pai": "Rr"}),
    ("heranca-quantitativa", {"calculo": "efeito", "minimo": -5, "maximo": 1e12, "genes": 10}),
    ("heranca-quantitativa", {"calculo": "efeito", "minimo": 0, "maximo": 1, "fenotipos": 7, "alelos": 0}),
    ("heranca-quantitativa", {"calculo": "cruzamento", "genotipo1": "AaBbCcDd", "genotipo2": "AaBbCcDd"}),
    ("ligacao-genica", {"arranjo": "trans", "taxa": 0}),
    ("ligacao-genica", {"arranjo": "cis", "taxa": 50}),
    ("mapa-genico", {"ab": 0.01, "bc": 40, "ac": 40.01}),
    ("mapa-genico", {"ab": 123456.78, "bc": 123456.78, "ac": 246913.56}),
    ("ligada-ao-sexo", {"mae": "XaXa", "pai": "XAY"}),
    ("ligada-ao-sexo", {"mae": "XXXx", "pai": "XxY", "heranca": "dominante"}),
    ("influenciada-pelo-sexo", {"tipo": "influenciada", "mae": "cc", "pai": "cc"}),
    ("ligacao-genica", {"arranjo": "trans", "taxa": 33.3333}),
    ("descendencia", {"chance": 0.25, "filhos": 3, "afetados": 1, "condicao": "ordem_definida"}),
    ("mutacao-genica", {"original": "AUGUACAAA", "mutada": "AUG-UAA-AAA"}),
    ("mutacao-genica", {"original": "ATG TTT GGC", "mutada": "ATG TTG GC"}),
    ("mutacao-genica", {"original": "GUC" * 40, "mutada": "GUC" * 39 + "GUA"}),
]
HARDY = [{"recessivos": 0.04, "populacao": 1000}, {"p": 0}, {"p": 1}, {"q": 0.5}, {"p": 1 / 3}]

# Um "document" mínimo, só com o que os desenhos usam, para conferir as medidas sem navegador.
ROTEIRO = """
class No {
  constructor(tag) { this.tag = tag; this.atributos = {}; this.filhos = []; }
  setAttribute(nome, valor) { this.atributos[nome] = String(valor); }
  append(...filhos) { this.filhos.push(...filhos); }
  get textContent() { return this.filhos.map((f) => (typeof f === "string" ? f : f.textContent)).join(""); }
}
let estreita = false;
globalThis.document = { createElement: (t) => new No(t), createElementNS: (_, t) => new No(t) };
globalThis.matchMedia = () => ({ matches: estreita });
const g = await import(process.argv[2]);
const f = await import(process.argv[3]);
let texto = "";
for await (const parte of process.stdin) texto += parte;
const { casos, hardy } = JSON.parse(texto);
const plano = (no) => (typeof no === "string" || !no ? no : { tag: no.tag, atributos: no.atributos, texto: no.textContent, filhos: no.filhos.map(plano) });
const desenhos = casos.map(([rota, corpo, valores]) => [false, true].map((modo) => { estreita = modo; return plano(g.DESENHOS[rota]?.(corpo, valores)) ?? null; }));
const tentar = (conta) => conta() ?? null;
console.log(JSON.stringify({
  desenhos,
  rotas: [...Object.keys(g.DESENHOS), ...Object.keys(g.FUNCOES)],
  genericos: ["cis", "trans"].map((m) => plano(g.GENERICOS["ligacao-genica"](m))),
  hardy: hardy.map(([corpo, valores]) => f.funcao("hardy-weinberg", corpo, valores)),
  mitose: g.etapasDaDivisao("mitose", 46), meiose: g.etapasDaDivisao("meiose", 46),
  chances: [{ chance: 0.25, filhos: 3 }, { chance: 0.5, filhos: 2, sexo: "menina" }, { chance: 0, filhos: 3 }, { chance: 1, filhos: 3 }, { chance: 0.3, filhos: 20 }].map(g.chancesPorFilhos),
  arvore: g.arvoreDeGametas("bBAa").gametas, grande: tentar(() => g.arvoreDeGametas("AaBbCcDdEe")),
  mapa: [[10, 5], [1e-6, 50], [50, 1e-6], [1, 1]].map((d) => g.lugaresDoMapa(d, 300)),
  pcr: [{ ciclos: 3 }, { ciclos: 30, iniciais: 5 }].map(g.ciclosDaPcr),
  molde: g.codonsAlinhados({ fita: "molde" }, { codons: ["AUG", "UUU"], aminoacidos: ["Met", "Fen"], codon_de_parada: "UAA" }),
  rnam: g.codonsAlinhados({ fita: "rnam" }, { codons: ["AUG"], aminoacidos: ["Met"], codon_de_parada: "UAA" }),
  mutacao: g.comparacaoDeCodons({ original: "GUG GAG", mutada: "gtg-gtg" }, { original: ["Val", "Glu"], mutada: ["Val", "Val"] }),
  parada: g.comparacaoDeCodons({ original: "AUGUACAAA", mutada: "AUGUAAAAA" }, { original: ["Met", "Tir", "Lis"], mutada: ["Met", "parada"] }),
  silenciosa: g.comparacaoDeCodons({ original: "GAG", mutada: "GAA" }, { original: ["Glu"], mutada: ["Glu"] }),
  gel: g.bandasDoGel({ mae: [2, 5, 9], filho: [2, 4, 12], suposto_pai: [4, 7] }, { paternas: [4, 12], ausentes: [12] }),
  fenotipos: ["A_B_", "A_bb", "aabb", "aa__ (epistático)", "Aa (intermediário)", "AA", "aa (característica 2)", "com ao menos um dominante", "demais (característica ausente)"].map(g.corDoFenotipo),
  homologos: ["Início (G1)", "Mitose", "Meiose I", "Meiose II"].map((etapa) => [0, 1, 2, 3].map((i) => g.homologosNaCelula(etapa, i))),
  origens: [["AB", "cis"], ["Ab", "cis"], ["aB", "cis"], ["Ab", "trans"], ["AB", "trans"]].map(([gameta, arranjo]) => g.origemDosAlelos(gameta, arranjo)),
  familias: [{ mae: "XaXA", pai: "XAY" }, { mae: "XdXd", pai: "XDY" }, { mae: "XaXa", pai: "XAY", heranca: "dominante" }].map(g.filhosLigadosAoX),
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

    def resolver(rota, corpo):
        r = cliente.post(f"/genetica/{rota}", json=corpo)
        assert r.status_code == 200, (rota, corpo, r.json())
        return r.json()["valores"]

    entrada = {"casos": [(rota, c, resolver(rota, c)) for rota, c in CASOS], "hardy": [(c, resolver("hardy-weinberg", c)) for c in HARDY]}
    execucao = subprocess.run(
        [node, pasta / "roteiro.js", (pasta / "graficos_genetica.js").as_uri(), (pasta / "funcoes.js").as_uri()],
        input=json.dumps(entrada), capture_output=True, text=True, timeout=60,
    )
    assert execucao.returncode == 0, execucao.stderr
    return json.loads(execucao.stdout)


def percorrer(no):
    if isinstance(no, dict):
        yield no
        for filho in no["filhos"]:
            yield from percorrer(filho)


def caixa(no):
    """Espaço aproximado de um texto de 15px, com 7,5px por letra."""
    x, y = float(no["atributos"]["x"]), float(no["atributos"]["y"])
    negrito = no["atributos"].get("class") in ("nome-da-etapa", "gameta", "nome")
    largura = (9 if negrito else 7.5) * len(no["texto"])
    estilo = no["atributos"].get("style", "")
    inicio = x if "start" in estilo else x - largura if "end" in estilo else x - largura / 2
    return inicio, y - 12, inicio + largura, y + 3


def conferir(desenho, onde):
    for no in percorrer(desenho):
        assert not any(ruim in valor for valor in [*no["atributos"].values(), no["texto"]] for ruim in ("NaN", "undefined", "Infinity", "[object")), (onde, no)
    for quadro in [n for n in percorrer(desenho) if n["tag"] == "svg"]:
        _, _, largura, altura = map(float, quadro["atributos"]["viewBox"].split())
        caixas = [(n["texto"], caixa(n)) for n in percorrer(quadro) if n["tag"] == "text"]
        for texto, (x0, y0, x1, y1) in caixas:
            assert x0 >= 0 and y0 >= 0 and x1 <= largura and y1 <= altura, (onde, texto, "sai do quadro")
        for i, (texto, a) in enumerate(caixas):
            for outro, b in caixas[:i]:
                assert not (a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]), (onde, texto, outro, "se sobrepõem")
        # Os textos da margem não encostam nas células.
        for n in percorrer(quadro):
            if n["tag"] == "circle" and "cheio" in n["atributos"].get("class", ""):
                x, y, r = (float(n["atributos"][k]) for k in ("cx", "cy", "r"))
                assert not any(a[0] < x - r < a[2] and a[1] < y < a[3] for _, a in caixas), onde
        for n in percorrer(quadro):
            if n["tag"] == "rect":
                x, y, w, h = (float(n["atributos"][k]) for k in ("x", "y", "width", "height"))
                assert x >= 0 and y >= 0 and w > 0 and h > 0 and x + w <= largura and y + h <= altura, (onde, n)


def test_todo_topico_tem_desenho(saida):
    assert set(saida["rotas"]) == set(CALCULOS)


@pytest.mark.parametrize("i", range(len(CASOS)), ids=[f"{i}-{r}" for i, (r, _) in enumerate(CASOS)])
def test_desenho_cabe_no_quadro(saida, i):
    rota, corpo = CASOS[i]
    for desenho, tela in zip(saida["desenhos"][i], ("computador", "celular")):
        if desenho is None:
            assert rota == "hardy-weinberg"
            continue
        conferir(desenho, (rota, corpo, tela))


def test_cromossomos_do_genitor(saida):
    for desenho, letras in zip(saida["genericos"], (["A", "B", "a", "b"], ["A", "b", "a", "B"])):
        conferir(desenho, letras)
        assert [n["texto"] for n in percorrer(desenho) if n["tag"] == "text"] == letras


def test_divisao(saida):
    assert [(e["celulas"], e["cromossomos"], e["duplicados"], e["dna"]) for e in saida["mitose"]] == [(1, 46, False, 46), (1, 46, True, 92), (2, 46, False, 46)]
    assert [(e["celulas"], e["cromossomos"], e["duplicados"], e["dna"]) for e in saida["meiose"]] == [(1, 46, False, 46), (1, 46, True, 92), (2, 23, True, 46), (4, 23, False, 23)]


def test_chances_dos_filhos(saida):
    esperado = [[27 / 64, 27 / 64, 9 / 64, 1 / 64], [9 / 16, 6 / 16, 1 / 16], [1, 0, 0, 0], [0, 0, 0, 1]]
    for chances, certo in zip(saida["chances"], esperado):
        assert chances == pytest.approx(certo)
    assert sum(saida["chances"][-1]) == pytest.approx(1)


def test_gametas_e_mapa(saida):
    assert saida["arvore"] == ["AB", "Ab", "aB", "ab"] and saida["grande"] is None
    certo, junto_a, junto_c, igual = saida["mapa"]
    assert certo == {"meio": 200, "foraDeEscala": False} and igual == {"meio": 150, "foraDeEscala": False}
    assert junto_a["foraDeEscala"] and junto_c["foraDeEscala"] and 0 < junto_a["meio"] < junto_c["meio"] < 300


def test_pcr(saida):
    poucos, muitos = saida["pcr"]
    assert [i["valor"] for i in poucos] == [1, 2, 4, 8]
    assert len(muitos) == 8 and muitos[-1]["valor"] == 5 * 2**30 and muitos[-1]["nome"] == "ciclo 30"


def test_codons(saida):
    assert [linha["celulas"] for linha in saida["molde"]] == [["TAC", "AAA", "ATT"], ["AUG", "UUU", "UAA"], ["Met", "Fen", "parada"]]
    assert [linha["celulas"] for linha in saida["rnam"]] == [["AUG", "UAA"], ["UAC", ""], ["Met", "parada"]]
    assert [linha.get("fortes") for linha in saida["mutacao"]] == [None, None, [False, True], [False, True]]
    # Na mutação silenciosa, o códon muda e o aminoácido não.
    assert [linha.get("fortes") for linha in saida["silenciosa"]] == [None, None, [True], [False]]


def test_so_as_bases_trocadas_tem_cor(saida):
    original, _, mutada, _ = saida["mutacao"]
    assert original["trocadas"] == mutada["trocadas"] == [[False] * 3, [False, True, False]]
    # Depois da parada nova, o códon AAA deixa de ser lido, mas não mudou.
    assert saida["parada"][0]["trocadas"] == [[False] * 3, [False, False, True], [False] * 3]
    assert saida["parada"][2]["trocadas"] == [[False] * 3, [False, False, True]]


def test_codigo_de_cores(saida):
    # 1 é dominante, 2 recessivo, 3 heterozigoto e 0, sem cor.
    assert saida["fenotipos"] == [1, 0, 2, 2, 3, 1, 2, 1, 0]
    inicio, mitose, meiose1, meiose2 = saida["homologos"]
    assert inicio == mitose == [[1, 2]] * 4
    assert meiose1[:2] == [[1], [2]] and meiose2 == [[1], [1], [2], [2]]
    assert saida["origens"] == [[1, 1], [1, 2], [2, 1], [1, 1], [1, 2]]


def cores(desenho):
    return {c for n in percorrer(desenho) for c in n["atributos"].get("class", "").split() if re.fullmatch(r"cor-[1-9]", c)}


def test_poucas_cores_e_sempre_com_legenda(saida):
    nomes = {"cor-1": "azul", "cor-2": "laranja", "cor-3": "verde", "cor-5": "vermelho"}
    for (rota, corpo), desenhos in zip(CASOS, saida["desenhos"]):
        for desenho in filter(None, desenhos):
            das_bases = rota in ("chargaff", "sintese-proteica", "mutacao-genica")
            assert len(cores(desenho)) <= (4 if das_bases else 3), (rota, corpo)
            # Com mais de uma cor, a legenda diz o que cada uma mostra; as bases têm a letra no próprio desenho.
            if len(cores(desenho)) > 1 and not das_bases:
                for cor in cores(desenho):
                    assert nomes[cor] in desenho["texto"].lower(), (rota, corpo, cor)


def test_gel(saida):
    assert [b["tamanho"] for b in saida["gel"]] == [12, 9, 7, 5, 4, 2]
    assert [b["tamanho"] for b in saida["gel"] if b["paterna"]] == [12, 4]
    assert [b["tamanho"] for b in saida["gel"] if b["ausente"]] == [12]


def test_heredograma_do_x(saida):
    portadora, afetada, dominante = saida["familias"]
    assert [p.get("estado") for p in portadora["pais"]] == ["ponto", None]
    assert [f.get("estado") for f in portadora["filhos"]] == [None, "ponto", None, "cheio"]
    assert [f.get("estado") for f in afetada["filhos"]] == ["ponto", "ponto", "cheio", "cheio"]
    assert [f.get("estado") for f in dominante["filhos"]] == ["cheio", "cheio", None, None]
    assert [f["sexo"] for f in portadora["filhos"]] == ["mulher", "mulher", "homem", "homem"]


def test_heredograma_concorda_com_a_api(saida):
    for (rota, corpo), desenhos in zip(CASOS, saida["desenhos"]):
        if rota == "ligada-ao-sexo":
            v = cliente.post(f"/genetica/{rota}", json=corpo).json()["valores"]
            cheios = sum(n["atributos"].get("class") == "pessoa cheia cor-5" for n in percorrer(desenhos[0]))
            letras = corpo["mae"][1] + corpo["mae"][3]
            dominante = corpo.get("heranca") == "dominante"
            pais = (any(c.isupper() for c in letras) == dominante) + (corpo["pai"][1].isupper() == dominante)
            assert (cheios - pais) / 4 == em_numero(v["afetados_total"]), corpo


def em_numero(texto):
    a, _, b = texto.partition("/")
    return int(a) / int(b or 1)


def test_hardy_weinberg(saida):
    for g in saida["hardy"]:
        assert len(g["curvas"]) == 3
        assert "null" not in json.dumps([g["curvas"], g["pontos"]])
        for p in g["pontos"]:
            assert g["x"][0] < p["x"] < g["x"][1] and g["y"][0] < p["y"] < g["y"][1]
    assert [p["y"] for p in saida["hardy"][0]["pontos"]] == pytest.approx([0.64, 0.32, 0.04])
    # Com p = 1/3, Aa e aa têm a mesma frequência e viram um ponto só.
    assert [p["papeis"] for p in saida["hardy"][-1]["pontos"]] == [["homozigotos dominantes"], ["heterozigotos", "homozigotos recessivos"]]


@pytest.mark.parametrize("rota", CALCULOS)
def test_modelo_simples(rota):
    calculo = CALCULOS[rota]
    assert calculo["formato"] == "simples"
    introducoes = [calculo["introducao"], *(o.get("introducao", []) for o in calculo.get("por_opcao", {"opcoes": {}})["opcoes"].values())]
    for termo, definicao in [par for introducao in introducoes for par in introducao]:
        assert termo.endswith(":") and definicao.endswith(".") and len(definicao) <= 90
    if "na_formula" in calculo:
        assert calculo["instrucao"].startswith("Clique nas letras da fórmula para digitar os valores.")


@pytest.mark.parametrize("rota", CALCULOS)
def test_toda_opcao_tem_exemplo(rota):
    calculo = CALCULOS[rota]
    exemplos = folhas(calculo["exemplos"]) if "exemplos" in calculo else [calculo["exemplo"]]
    for campo in calculo["campos"]:
        if campo["tipo"] == "escolha":
            assert {e[campo["nome"]] for e in exemplos if campo["nome"] in e} == {valor for valor, _ in campo["opcoes"]}, campo["nome"]


def test_descendencia_pede_os_tres_numeros_na_formula():
    modelos = folhas(CALCULOS["descendencia"]["modelo"])
    assert len(modelos) == 9
    for linhas in modelos:
        assert set(re.findall(r"\{(\w+):", " ".join(linhas))) == {"chance", "filhos", "afetados"}
