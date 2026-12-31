"""Gráficos e desenhos de Física (app/web/graficos_fisica.js), conferidos com node e uma página de mentira."""

import asyncio
import json
import re
import shutil
import subprocess
from math import cos, radians
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

WEB = Path(__file__).parent.parent / "app/web"
cliente = TestClient(app)
FISICA = next(m for m in json.loads((WEB / "calculos.json").read_text(encoding="utf-8")) if m["id"] == "fisica")
CALCULOS = {c["rota"]: c for c in FISICA["calculos"]}
LARGURAS = {"computador": 600, "celular": 360}


def exemplos(calculo):
    return [calculo["exemplo"], *calculo.get("exemplos", {"opcoes": {}})["opcoes"].values()]


EXTRAS = [
    ("soma-de-vetores", {"a": 5, "b": 5, "angulo": 180}),
    ("soma-de-vetores", {"a": 3, "b": 4, "angulo": 0}),
    ("soma-de-vetores", {"a": 3, "b": 8, "angulo": 180}),
    ("soma-de-vetores", {"a": 6, "b": 6, "angulo": 120}),
    ("soma-de-vetores", {"a": 10, "b": 4, "angulo": 150}),
    ("soma-de-vetores", {"a": 7.25, "b": 3.5, "angulo": 20}),
    *[("decomposicao-de-vetor", {"modulo": 10, "angulo": a}) for a in (0, 5, 60, 90, 120, 180, 210, 270, 300, 350, 360)],
    ("encontro-de-moveis", {"s1": 50, "v1": -5, "s2": 0, "v2": 0}),
    ("encontro-de-moveis", {"s1": 0, "v1": 20, "s2": 100, "v2": 15}),
    ("muv", {"v0": 20, "a": -10, "d": 15}),
    ("muv", {"v": 5, "a": 2, "d": 4}),
    ("muv", {"v0": 20, "a": -10, "t": 3}),
    ("muv", {"v0": 0, "v": 72, "t": 5, "velocidade_em_kmh": True}),
    ("muv", {"v0": 5, "a": 0, "t": 4}),
    ("lancamento", {"v0": 10, "angulo": 0, "altura": 20}),
    ("lancamento", {"v0": 10, "angulo": 90, "altura": 15}),
    ("lancamento", {"v0": 30, "angulo": 1}),
    ("lancamento", {"v0": 30, "angulo": 89}),
    ("lancamento", {"v0": 20, "angulo": 45, "altura": 30}),
    ("lancamento", {"v0": 0, "altura": 20}),
    ("lancamento", {"v0": 20, "angulo": -30, "altura": 10}),
    ("lancamento", {"v0": 5, "angulo": -90, "altura": 10}),
    ("alavanca", {"f1": 100, "d1": 2, "d2": 2}),
    ("colisao", {"m1": 2, "v1": 3, "m2": 2, "v2": -3, "restituicao": 0}),
    ("bloco", {"massa": 2, "forca": 10, "atrito": 0.2}),
    ("bloco", {"massa": 2, "forca": -10, "atrito": 0.2}),
    ("bloco", {"massa": 3, "angulo": 30, "atrito": 0.2}),
    ("bloco", {"massa": 3, "angulo": 10, "forca": 20, "atrito": 0.3}),
    ("bloco", {"massa": 3, "angulo": 30, "forca": 10, "atrito": 0.6}),
    ("bloco", {"massa": 3, "angulo": 60, "forca": -20, "atrito": 0.5}),
    ("bloco", {"massa": 3, "angulo": 85, "forca": 20}),
    ("bloco", {"massa": 100, "forca": 1, "atrito": 0.2}),
    ("colisao", {"m1": 2, "v1": 6, "m2": 4, "restituicao": 0}),
    ("colisao", {"m1": 3, "v1": 5, "m2": 3000, "v2": -2, "restituicao": 0.5}),
    ("alavanca", {"f1": 10, "d1": 5, "d2": 0.1}),
    ("alavanca", {"f1": 10, "d1": 0.1, "d2": 5}),
    ("prensa-hidraulica", {"f1": 100, "a1": 0.01, "a2": 0.5}),
    ("prensa-hidraulica", {"f1": 1, "a1": 5, "a2": 0.001}),
    *[("trabalho", {"forca": 10, "deslocamento": 4, "angulo": a}) for a in (0, 20, 90, 150, 180)],
    ("energia-mecanica", {"massa": 2, "v0": 10, "h0": 5, "h": 3}),
    ("energia-mecanica", {"massa": 2, "v0": 10, "h0": 0, "v": 0}),
    ("leis-de-kepler", {"r1": 10, "t1": 5, "r2": 1}),
    ("resistores", {"resistores": [10, 20, 30, 40, 50, 60], "associacao": "serie", "tensao": 100}),
    ("resistores", {"resistores": [10, 20, 30, 40, 50, 60, 70, 80], "associacao": "paralelo"}),
    ("resistores", {"resistores": [1000, 2200, 4700], "associacao": "paralelo", "tensao": 12}),
    ("resistores", {"resistores": [10] * 8, "associacao": "paralelo", "tensao": 12}),
    ("associacao-de-capacitores", {"capacitancias": [1, 2, 3, 4], "associacao": "serie"}),
    *[("cordas-e-tubos", {"tipo": t, "comprimento": 1, "harmonico": h}) for t in ("corda", "aberto", "fechado") for h in (1, 5)],
    ("cordas-e-tubos", {"tipo": "corda", "comprimento": 1, "harmonico": 20}),
    ("nivel-sonoro", {"nivel": 0}),
    ("efeito-doppler", {"frequencia": 100, "fonte": 300, "observador": 20}),
    ("efeito-doppler", {"frequencia": 100, "observador": 20, "movimento": "afastamento"}),
    ("efeito-doppler", {"frequencia": 100, "fonte": 20, "observador": 20, "movimento": "fonte_atras"}),
    ("efeito-doppler", {"frequencia": 100, "fonte": 300, "observador": 20, "movimento": "ouvinte_atras"}),
    ("refracao", {"n1": 1.5, "n2": 1, "angulo": 30}),
    ("refracao", {"n1": 1.5, "n2": 1, "angulo": 60}),
    ("refracao", {"n1": 2.4, "n2": 1, "angulo": 26}),
    ("refracao", {"n1": 1, "n2": 1.33, "angulo": 0}),
    ("refracao", {"n1": 1, "n2": 1.33, "angulo": 85}),
    ("refracao", {"n1": 1.33, "n2": 1.33, "angulo": 5}),
    *[("espelhos-e-lentes", {"foco": f, "objeto": o}) for f, o in ((20, 40), (20, 10), (-20, 20), (20, 25), (10, 100), (-30, 10))],
    ("maquina-termica", {"calor_quente": 1000, "trabalho": 5}),
    ("maquina-termica", {"calor_quente": 1000, "calor_frio": 10}),
    ("energia-do-foton", {"comprimento": 700, "trabalho": 2.3}),
    ("gases", {"p1": 2, "v1": 3, "t1": 300, "v2": 6, "t2": 300}),
    ("equilibrio-termico", {"m1": 100, "c1": 1, "t1": -10, "m2": 50, "c2": 0.5, "t2": 40}),
    ("aceleracao-da-gravidade", {"massa": 6, "raio": 6.4, "altitude": 30}),
    ("centro-de-massa", {"massas": [1, 3], "xs": [0, 4]}),
    ("centro-de-massa", {"massas": [1, 1], "xs": [2, 2]}),
    ("potencial-eletrico", {"q": -4e-6, "d": 0.2}),
    ("gerador-real", {"fem": 12, "resistencia_interna": 1, "resistencia_externa": 1000}),
]
CASOS = [(rota, corpo) for rota, c in CALCULOS.items() for corpo in exemplos(c)] + EXTRAS
# Valores muito grandes, muito pequenos ou muito diferentes: podem ficar sem desenho, mas não podem quebrar.
EXTREMOS = [
    (rota, {**corpo, nome: extremo}) for rota, c in CALCULOS.items() for corpo in exemplos(c)[:1]
    for nome, valor in corpo.items() if isinstance(valor, (int, float)) for extremo in (0, -3, 1e-9, 1e9, 1e12)
]
SEM_DESENHO = [
    ("soma-de-vetores", {"a": 1, "b": 1000, "angulo": 30}), ("leis-de-kepler", {"r1": 1, "t1": 1, "r2": 100}),
    ("energia-do-foton", {"comprimento": 400}), ("cordas-e-tubos", {"tipo": "corda", "comprimento": 1, "harmonico": 50}),
    ("equilibrio-termico", {"m1": 1, "c1": 1, "t1": 20, "m2": 1, "c2": 1, "t2": 20}), ("trabalho", {"forca": 0, "deslocamento": 4}),
    ("energia-mecanica", {"massa": 2, "h0": 5, "h": -5}), ("muv", {"v0": 5, "a": 2, "t": 0}),
    ("resistores", {"resistores": [1] * 9, "associacao": "serie"}), ("espelhos-e-lentes", {"foco": 1, "objeto": 100}),
]

ROTEIRO = r"""
class No {
  constructor(tag) { this.tagName = tag; this.atributos = {}; this.filhos = []; this.eventos = {}; }
  set className(v) { this.atributos.class = v; }
  get className() { return this.atributos.class; }
  get classList() { return { add: (c) => { this.className = `${this.className} ${c}`; } }; }
  setAttribute(n, v) { this.atributos[n] = String(v); }
  append(...f) { this.filhos.push(...f); }
  replaceChildren(...f) { this.filhos = f; }
  addEventListener(n, f) { this.eventos[n] = f; }
  get textContent() { return this.filhos.map((f) => (typeof f === "string" ? f : f.textContent)).join(""); }
  toJSON() { return [this.tagName, this.atributos, this.filhos]; }
}
globalThis.document = { createElementNS: (_, tag) => new No(tag), createElement: (tag) => new No(tag) };
let estreita = false;
globalThis.matchMedia = () => ({ matches: estreita });
const pasta = process.argv.at(-1);
const { desenharGrafico, desenharGenerico } = await import(`${pasta}/graficos.js`);
const fisica = await import(`${pasta}/graficos_fisica.js`);
const { funcao } = await import(`${pasta}/funcoes.js`);
let texto = "";
for await (const parte of process.stdin) texto += parte;
const { casos, genericos } = JSON.parse(texto);
const saida = {};
for (const largura of ["computador", "celular"]) {
  estreita = largura === "celular";
  saida[largura] = casos.map(([rota, corpo, valores]) => {
    const figura = desenharGrafico(rota, corpo, valores) ?? null;
    if (rota !== "espelhos-e-lentes" || !figura) return [JSON.parse(JSON.stringify(figura))];
    // A lente aparece primeiro; o botão troca para o espelho.
    const lente = JSON.parse(JSON.stringify(figura));
    figura.filhos[1].filhos[1].eventos.click();
    return [lente, JSON.parse(JSON.stringify(figura))];
  });
}
saida.genericos = genericos.map(([rota, modo]) => desenharGenerico(rota, modo) ?? null);
saida.contas = casos.map(([rota, corpo, valores]) => (fisica.FUNCOES[rota] ? funcao(rota, corpo, valores) ?? null : null));
saida.raios = casos.map(([rota, , valores]) => (rota === "espelhos-e-lentes" ? [true, false].map((lente) => {
  const g = fisica.raiosPrincipais(lente, valores);
  return { ...g, naImagem: g.raios.map((r) => r(valores.imagem)), noFoco: g.raios[0](valores.foco) };
}) : null));
saida.rotas = [Object.keys(fisica.FUNCOES), Object.keys(fisica.DESENHOS), Object.keys(fisica.GENERICOS)];
console.log(JSON.stringify(saida));
"""


async def responder(casos):
    """[(status, resposta)] de cada (rota, corpo), chamando a API direto, sem o TestClient: são quase mil chamadas,
    e montar um cliente para cada uma levava sete vezes mais tempo do que as contas."""

    async def pedir(rota, corpo):
        enviado = []

        async def receber():
            return {"type": "http.request", "body": json.dumps(corpo).encode()}

        async def enviar(mensagem):
            enviado.append(mensagem)

        caminho = f"/fisica/{rota}"
        await app({"type": "http", "method": "POST", "path": caminho, "raw_path": caminho.encode(), "root_path": "", "query_string": b"",
                   "headers": [(b"content-type", b"application/json")]}, receber, enviar)
        return enviado[0]["status"], json.loads(b"".join(m.get("body", b"") for m in enviado[1:]))

    return [await pedir(rota, corpo) for rota, corpo in casos]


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
    casos, indices = [], {}
    grupos = [(grupo, *caso) for grupo, lista in (("casos", CASOS), ("extremos", EXTREMOS), ("sem", SEM_DESENHO)) for caso in lista]
    for (grupo, rota, corpo), (status, resposta) in zip(grupos, asyncio.run(responder([caso[1:] for caso in grupos])), strict=True):
        if grupo != "extremos":
            assert status == 200, (rota, corpo, resposta)
        if status == 200:
            indices.setdefault(grupo, []).append(len(casos))
            casos.append((rota, corpo, resposta["valores"]))
    genericos = [(rota, opcao) for rota, c in CALCULOS.items() for opcao in (c["modelo"]["opcoes"] if isinstance(c.get("modelo"), dict) else [None])]
    execucao = subprocess.run([node, pasta / "roteiro.js", pasta.as_uri()], input=json.dumps({"casos": casos, "genericos": genericos}), capture_output=True, text=True, timeout=60)
    assert execucao.returncode == 0, execucao.stderr
    # desenharGrafico escreve os erros no console, em vez de quebrar a página.
    assert not execucao.stderr, execucao.stderr
    return json.loads(execucao.stdout) | {"dados": casos, "indices": indices, "pedidos": genericos}


def nos(no):
    if isinstance(no, list):
        yield no
        for filho in no[2]:
            yield from nos(filho)


def texto_de(no):
    return no if isinstance(no, str) else "".join(map(texto_de, no[2]))


def caixas_de_texto(quadro):
    """[texto, esquerda, topo, direita, base] de cada texto, com a largura estimada."""
    caixas = []

    def visitar(no, numeros=False):
        if not isinstance(no, list):
            return
        tag, atributos, filhos = no
        numeros = numeros or "numeros" in atributos.get("class", "")
        if tag == "text":
            tamanho = 17 if atributos.get("class") == "nome" else 13 if numeros else 15
            texto = texto_de(no)
            largura = len(texto) * tamanho * 0.5
            x, y = float(atributos["x"]), float(atributos["y"])
            estilo = atributos.get("style", "")
            esquerda = x - largura if "end" in estilo else x if "start" in estilo else x - largura / 2
            caixas.append((texto, esquerda, y - tamanho * 0.72, esquerda + largura, y + 1))
        for filho in filhos:
            visitar(filho, numeros)

    visitar(quadro)
    return caixas


def conferir(figura, contexto, sobreposicao=True):
    assert not re.search(r"NaN|Infinity|undefined|null", json.dumps(figura)), contexto
    quadros = [n for n in nos(figura) if n[0] == "svg" and n[1].get("class") != "amostra"]
    assert len(quadros) == 1, contexto
    _, _, largura, altura = map(float, quadros[0][1]["viewBox"].split())
    caixas = caixas_de_texto(quadros[0])
    for texto, x0, y0, x1, y1 in caixas:
        assert -1 <= x0 and x1 <= largura + 1 and 0 <= y0 and y1 <= altura, (contexto, texto, (x0, y0, x1, y1))
    if sobreposicao:
        for i, a in enumerate(caixas):
            for b in caixas[i + 1:]:
                assert not (a[0] != "×" and b[0] != "×" and a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]), (contexto, a, b)
    assert next(texto_de(n) for n in nos(figura) if n[0] == "figcaption").strip(), contexto


@pytest.mark.parametrize("largura", LARGURAS)
@pytest.mark.parametrize("indice", range(len(CASOS)), ids=[f"{r}-{i}" for i, (r, _) in enumerate(CASOS)])
def test_textos_cabem_e_nao_se_cobrem(saida, indice, largura):
    rota, corpo, _ = saida["dados"][indice]
    com_grafico = rota in {*saida["rotas"][0], *saida["rotas"][1]}
    for figura in saida[largura][indice]:
        if not com_grafico:
            assert figura is None
            continue
        assert figura, (rota, corpo)
        conferir(figura, (rota, corpo, largura))


def test_valores_extremos_nao_quebram(saida):
    for largura in LARGURAS:
        for i in saida["indices"]["extremos"]:
            for figura in saida[largura][i]:
                assert not re.search(r"NaN|Infinity|undefined", json.dumps(figura)), saida["dados"][i]


def test_sem_desenho_quando_nao_ha_o_que_mostrar(saida):
    for i in saida["indices"]["sem"]:
        assert saida["computador"][i] == [None], saida["dados"][i]


def test_desenhos_com_letras(saida):
    feitos = set()
    for (rota, modo), figura in zip(saida["pedidos"], saida["genericos"]):
        if figura:
            feitos.add(rota)
            assert figura[1]["class"] == "grafico generico"
            conferir(figura, (rota, modo))
    assert feitos == set(saida["rotas"][2])


def test_rotas_existem(saida):
    funcoes, desenhos, genericos = map(set, saida["rotas"])
    assert funcoes | desenhos | genericos <= set(CALCULOS)
    assert not funcoes & desenhos


def conta(saida, rota, **corpo):
    return saida["contas"][next(i for i, (r, c, _) in enumerate(saida["dados"]) if (r, c) == (rota, corpo))]


def pontos(g):
    return {p["nome"]: (p["x"], p["y"]) for p in g["pontos"]}


def test_pontos_dentro_da_janela(saida):
    for (rota, corpo, _), g in zip(saida["dados"], saida["contas"]):
        for p in g["pontos"] if g else []:
            assert g["x"][0] <= p["x"] <= g["x"][1] and g["y"][0] <= p["y"] <= g["y"][1], (rota, corpo, p)


def test_valores_conhecidos(saida):
    g = conta(saida, "muv", v0=20, a=-10, d=15)
    assert pontos(g) == {"A": (0, 20), "B": (1, 10), "C": (3, -10)} and len(g["curvas"]) == 1
    # Chega a 5 m/s com a = 2 m/s² em 4 m: saiu a 3 m/s ou a -3 m/s.
    g = conta(saida, "muv", v=5, a=2, d=4)
    assert pontos(g) == {"A": (0, 3), "B": (1, 5), "C": (0, -3), "D": (4, 5)} and len(g["curvas"]) == 2
    g = conta(saida, "encontro-de-moveis", unidades="km", s1=0, v1=80, s2=300, v2=-70)
    assert pontos(g) == {"E": (2, 160)}
    g = conta(saida, "gerador-real", fem=12, resistencia_interna=1, resistencia_externa=5)
    assert pontos(g) == {"P": (2, 10), "E": (0, 12), "C": (12, 0)}
    g = conta(saida, "gases", p1=1, v1=6, t1=300, v2=3, t2=450)
    assert pontos(g) == {"1": (6, 1), "2": (3, 3)}
    assert len(conta(saida, "gases", p1=2, v1=3, t1=300, v2=6, t2=300)["curvas"]) == 1
    g = conta(saida, "energia-cinetica", m=1000, v=20)
    assert pontos(g) == {"A": (20, 200000), "B": (40, 800000)}
    g = conta(saida, "campo-eletrico", q=4e-6, d=2)
    assert pontos(g)["B"] == pytest.approx((4, 2250))
    g = conta(saida, "energia-do-foton", comprimento=300, trabalho=2)
    assert pontos(g)["A"] == pytest.approx((10, 2.14)) and pontos(g)["f₀"] == pytest.approx((2 / 0.414, 0))
    # Luz abaixo da frequência mínima: energia zero, e não negativa.
    assert pontos(conta(saida, "energia-do-foton", comprimento=700, trabalho=2.3))["A"][1] == 0


def test_lancamento(saida):
    g = conta(saida, "lancamento", v0=20, angulo=30)
    p = pontos(g)
    assert p["H"] == pytest.approx((20 * cos(radians(30)), 5)) and p["C"] == pytest.approx((40 * cos(radians(30)), 0))
    assert (g["x"][1] - g["x"][0]) / (g["y"][1] - g["y"][0]) == pytest.approx(1.6)
    # No horizontal, o ponto mais alto é o do lançamento.
    g = conta(saida, "lancamento", v0=10, angulo=0, altura=20)
    assert g["pontos"][0]["papeis"] == ["lançamento", "altura máxima"]
    assert "escalas diferentes" in conta(saida, "lancamento", v0=30, angulo=1)["notas"][0]


def test_raios_se_encontram_na_imagem(saida):
    """Os dois raios principais, ou os seus prolongamentos, passam pela ponta da imagem."""
    for (rota, _, v), sistemas in zip(saida["dados"][:len(CASOS)], saida["raios"]):
        if sistemas:
            lente, espelho = sistemas
            for g in sistemas:
                assert g["naImagem"] == pytest.approx([v["aumento"]] * 2)
                assert g["noFoco"] == pytest.approx(0)
            # Imagem real: do outro lado da lente, e do mesmo lado do objeto no espelho.
            assert (lente["imagem"][0] > 0) == (v["imagem"] > 0) == (espelho["imagem"][0] < 0)


def setas(figura, com_cor=False):
    """Início e fim de cada seta grossa; com_cor traz também a classe da cor."""
    caminhos = [n[1] for n in nos(figura) if n[0] == "path"]
    lista = []
    for haste, ponta in zip(caminhos, caminhos[1:]):
        (tipo, *cor), (final, *cor_da_ponta) = haste["class"].split(), ponta["class"].split()
        if tipo == "curva" and final == "ponta":
            assert cor[-1:] == cor_da_ponta, "a ponta tem a cor da haste"
            lugares = tuple(tuple(map(float, re.match(r"M(\S+) ([^L]+)L", c["d"]).groups())) for c in (haste, ponta))
            lista.append((cor[-1] if cor else None, lugares) if com_cor else lugares)
    return lista


def desenho(saida, rota, **corpo):
    return saida["computador"][next(i for i, (r, c, _) in enumerate(saida["dados"]) if (r, c) == (rota, corpo))][0]


@pytest.mark.parametrize("forca, sentido_do_atrito", [(10, -1), (-10, 1)])
def test_atrito_contra_o_movimento(saida, forca, sentido_do_atrito):
    peso, normal, aplicada, atrito = setas(desenho(saida, "bloco", massa=2, forca=forca, atrito=0.2))
    assert peso[1][1] > peso[0][1] and normal[1][1] < normal[0][1]
    assert (aplicada[1][0] - aplicada[0][0]) * forca > 0
    assert (atrito[1][0] - atrito[0][0]) * sentido_do_atrito > 0
    # Tamanhos proporcionais: P = 20 N, F = 10 N e Fat = 4 N.
    tamanho = [abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in (peso, normal, aplicada, atrito)]
    assert [t / tamanho[0] for t in tamanho] == pytest.approx([1, 1, 0.5, 0.2])


def test_atrito_no_plano_inclinado(saida):
    # Sem força, o bloco escorrega: o atrito aponta para cima do plano (direita e para cima).
    *_, (de, ate) = setas(desenho(saida, "bloco", massa=3, angulo=30, atrito=0.2))
    assert ate[0] > de[0] and ate[1] < de[1]


def test_colisao_mostra_o_sentido(saida):
    antes, volta, segue = setas(desenho(saida, "colisao", m1=2, v1=6, m2=4, v2=0, restituicao=1))
    assert antes[1][0] > antes[0][0] and volta[1][0] < volta[0][0] and segue[1][0] > segue[0][0]


def test_cargas_atraem_e_repelem(saida):
    a, b, c, d = setas(desenho(saida, "lei-de-coulomb", q1=2e-5, q2=5e-5, d=3))
    assert a[1][0] < a[0][0] and b[1][0] > b[0][0]  # mesmo sinal: para fora
    assert c[1][0] > c[0][0] and d[1][0] < d[0][0]  # sinais opostos: uma para a outra


def test_reflexao_total_volta_para_o_meio_1(saida):
    # O corpo do raio fica acima da superfície, que está no meio do quadro.
    *_, (de, ate) = setas(desenho(saida, "refracao", n1=1.5, n2=1, angulo=60))
    assert ate[1] < de[1] and ate[0] > de[0]
    *_, (de, ate) = setas(desenho(saida, "refracao", n1=1.5, n2=1, angulo=30))
    assert ate[1] > de[1] and ate[0] > de[0]


# ---------- cores ----------

# O que cada cor quer dizer em cada desenho: um texto do quadro (ou, na energia mecânica e no nó da onda, da legenda).
# Um desenho pintado com uma cor que não está aqui faz o teste falhar.
SIGNIFICADO_DA_COR = {
    "soma-de-vetores": {1: "a = ", 2: "b = ", 3: "S = "}, "decomposicao-de-vetor": {1: "V = "},
    "bloco": {2: "F = ", 3: "Fat = ", 4: "P = "}, "colisao": {1: "m₁", 2: "m₂"}, "alavanca": {1: "F₁ = ", 2: "F₂ = "},
    "prensa-hidraulica": {1: "F₁ = ", 2: "F₂ = "}, "trabalho": {1: "d = ", 2: "F = "}, "movimento-circular": {1: "v = ", 3: "a = "},
    "energia-mecanica": {1: "À esquerda, em azul, fica a energia cinética", 2: "à direita, em laranja, a potencial"},
    "leis-de-kepler": {1: "R₁ = ", 2: "R₂ = "}, "resistores": {1: "i", 2: "U = "}, "associacao-de-capacitores": {2: "U = "},
    "lei-de-coulomb": {1: "−", 5: "+"}, "cordas-e-tubos": {1: "de onda|ondas|meia onda", 2: "nó"}, "efeito-doppler": {1: "frente de onda", 2: "fonte", 3: "ouvinte"},
    "refracao": {1: "θ₁|n₁", 2: "θ₂|n₂"}, "espelhos-e-lentes": {1: "objeto", 2: "imagem"}, "nivel-sonoro": {1: "dB", 5: "dB"},
    "maquina-termica": {1: "Fonte fria", 5: "Fonte quente"},
    # Com letras, antes da conta.
    "forca-centripeta": {1: "v", 2: "Fc"}, "pressao-hidrostatica": {2: "p"}, "empuxo": {2: "E", 4: "P"}, "gravitacao": {2: "F"},
    "campo-eletrico": {1: "−", 5: "+"}, "campo-de-um-fio": {1: "i", 3: "B"}, "forca-magnetica-carga": {1: "v", 2: "F", 3: "B"},
    "forca-magnetica-fio": {1: "i", 2: "F", 3: "B"}, "transformador": {1: "U₁", 2: "U₂"}, "resistividade": {2: "A"}, "dilatacao": {2: "ΔL"},
    "conducao-de-calor": {1: "frio", 5: "quente"}, "primeira-lei-termodinamica": {5: "Q"}, "periodo-de-oscilacao": {1: "O pêndulo vai|O corpo vai"},
}
# Estes pares se confundem, ainda mais no daltonismo.
PARES_PROIBIDOS = [{1, 4}, {2, 5}, {3, 5}, {4, 5}]


def cores(no):
    return {int(c) for n in nos(no) for c in re.findall(r"\bcor-(\d+)", n[1].get("class", ""))}


def todas_as_figuras(saida):
    """(rota, figura, é um gráfico em eixos?) dos resultados, nas duas larguras, e dos desenhos com letras."""
    for largura in LARGURAS:
        for (rota, _, _), figuras in zip(saida["dados"], saida[largura]):
            yield from ((rota, f, rota in saida["rotas"][0]) for f in figuras if f)
    yield from ((rota, f, False) for (rota, _), f in zip(saida["pedidos"], saida["genericos"]) if f)


def test_nenhuma_cor_fixa_no_codigo(saida):
    codigo = (WEB / "graficos_fisica.js").read_text(encoding="utf-8")
    assert not re.findall(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgb|hsl|oklch|color-mix)a?\(|\b(?:fill|stroke|color)\s*:", codigo)
    # A cor vem só das classes: nenhuma forma tem cor própria, e só existem as cinco de estilo.css.
    for rota, figura, _ in todas_as_figuras(saida):
        assert not any({"fill", "stroke"} & set(n[1]) for n in nos(figura)), rota
        assert cores(figura) <= {1, 2, 3, 4, 5}, rota


def test_poucas_cores_e_sem_pares_que_se_confundem(saida):
    for rota, figura, _ in todas_as_figuras(saida):
        usadas = cores(figura)
        assert len(usadas) <= 3 and not any(par <= usadas for par in PARES_PROIBIDOS), (rota, usadas)


def test_cor_nunca_e_a_unica_pista(saida):
    vistas = {}
    for rota, figura, em_eixos in todas_as_figuras(saida):
        # As letras ficam na cor do texto.
        assert not any(cores(n) for n in nos(figura) if n[0] in ("text", "figcaption") and not any(f[0] == "svg" for f in nos(n))), rota
        if em_eixos:
            # Cada curva tem o seu tipo de traço, e a legenda mostra o traço ao lado do nome.
            curvas = [n[1]["class"] for n in nos(figura) if n[0] == "path" and n[1].get("class", "").startswith("curva")]
            assert len({re.sub(r" ?cor-\d", "", c) for c in curvas}) == len(set(curvas)), rota
            continue
        textos = [texto_de(n) for n in nos(figura) if n[0] in ("text", "figcaption")]
        for cor in cores(figura):
            opcoes = SIGNIFICADO_DA_COR[rota][cor].split("|")
            assert any(t.startswith(o) or (len(o) > 1 and o in t) for t in textos for o in opcoes), (rota, cor, textos)
            vistas.setdefault(rota, set()).add(cor)
    # Nada sobrando na tabela.
    assert vistas == {rota: set(c) for rota, c in SIGNIFICADO_DA_COR.items()}


def test_cores_das_forcas_e_dos_corpos(saida):
    # Peso e normal em roxo, força em laranja e atrito em verde.
    assert [cor for cor, _ in setas(desenho(saida, "bloco", massa=2, forca=10, atrito=0.2), com_cor=True)] == ["cor-4", "cor-4", "cor-2", "cor-3"]
    # Cada corpo tem a mesma cor antes e depois. O corpo 2 está parado no começo, e por isso são três setas.
    batida = desenho(saida, "colisao", m1=2, v1=6, m2=4, v2=0, restituicao=1)
    assert [cor for cor, _ in setas(batida, com_cor=True)] == ["cor-1", "cor-1", "cor-2"]
    assert [n[1]["class"] for n in nos(batida) if n[0] == "rect"] == ["barra cor-1", "barra cor-2"] * 2
    # Juntos, os dois têm uma velocidade só, que não é de nenhum deles.
    assert [cor for cor, _ in setas(desenho(saida, "colisao", m1=2, v1=6, m2=4, restituicao=0), com_cor=True)] == ["cor-1", None]


def test_projecao_da_forca_no_deslocamento(saida):
    """F·cos θ termina embaixo da ponta de F e troca de lado quando a força atrapalha."""
    for angulo, sentido in ((20, 1), (150, -1)):
        figura = desenho(saida, "trabalho", forca=10, deslocamento=4, angulo=angulo)
        _, forca, projecao = setas(figura)
        assert projecao[0] == forca[0] and projecao[1][0] == pytest.approx(forca[1][0]) and (projecao[1][0] - projecao[0][0]) * sentido > 0
    # A 90°, não há projeção: a força não realiza trabalho.
    assert "F·cos θ" not in texto_de(desenho(saida, "trabalho", forca=10, deslocamento=4, angulo=90))


def test_nome_do_resistor_nao_cobre_o_ramo_ao_lado(saida):
    """No celular, com oito ramos juntos, os nomes sobem para cima do fio, que fica em y = 28."""
    indice = next(i for i, (r, c, _) in enumerate(saida["dados"]) if r == "resistores" and c["resistores"] == [10] * 8)
    nomes = [n for n in nos(saida["celular"][indice][0]) if n[0] == "text" and texto_de(n).startswith("R")]
    assert len(nomes) == 8 and all(float(n[1]["y"]) < 28 for n in nomes)


def test_temperatura_menor_em_azul(saida):
    """A primeira curva é a azul (cor-1): fica com o corpo, ou o gás, mais frio."""
    g = conta(saida, "equilibrio-termico", m1=100, c1=1, t1=-10, m2=50, c2=0.5, t2=40)
    assert [c["nome"] for c in g["curvas"]] == ["corpo 1 (esquenta)", "corpo 2 (esfria)"]
    for (rota, _, v), g in zip(saida["dados"], saida["contas"]):
        if g and rota == "equilibrio-termico":
            inicio = [c["trechos"][0][0][1] for c in g["curvas"]]
            assert inicio == sorted(inicio)
        if g and rota == "gases" and len(g["curvas"]) == 2:
            assert v["t1"] != v["t2"] and g["curvas"][0]["trechos"][0][-1][1] < g["curvas"][1]["trechos"][0][-1][1]


@pytest.mark.parametrize("rota", CALCULOS)
def test_modelo_simples_em_todos_os_topicos(rota):
    calculo = CALCULOS[rota]
    assert calculo["formato"] == "simples"
    # Só o centro de massa não tem números soltos para digitar na fórmula: são três listas.
    assert calculo.get("na_formula", False) == (rota != "centro-de-massa")
    for opcao in calculo.get("por_opcao", {"opcoes": {}})["opcoes"].values():
        for termo, definicao in opcao.get("introducao", []):
            assert termo.endswith(":") and definicao.endswith(".") and len(definicao) <= 90, definicao


@pytest.mark.parametrize("rota", [r for r, c in CALCULOS.items() if any(f["tipo"] == "escolha" for f in c["campos"])])
def test_toda_opcao_tem_exemplo(rota):
    calculo = CALCULOS[rota]
    campo = next(f for f in calculo["campos"] if f["tipo"] == "escolha")
    assert calculo["exemplos"]["campo"] == campo["nome"]
    assert set(calculo["exemplos"]["opcoes"]) == {valor for valor, _ in campo["opcoes"]}


def test_resultado_da_maquina_traz_a_energia_que_faltava():
    r = cliente.post("/fisica/maquina-termica", json={"calor_quente": 1000, "calor_frio": 700, "t_quente": 500, "t_fria": 300}).json()
    assert r["resultado"] == "τ = 300 J; Rendimento: η = 30%; Rendimento máximo (Carnot): 40%"
