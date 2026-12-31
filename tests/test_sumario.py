"""Sumário (app/web/sumario.js): tem todos os cálculos, e todo atalho leva a uma opção que existe."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

WEB = Path(__file__).parent.parent / "app/web"
MATERIAS = json.loads((WEB / "calculos.json").read_text(encoding="utf-8"))
BUSCAS = ["", "losango", "FUNÇÃO racional", "funcao racional", "bhaskara", "torque", "pitagoras", "juros compostos", "genética", "xyz", "  ", "vídeo"]

ROTEIRO = """
const s = await import(process.argv.at(-1));
let texto = "";
for await (const parte of process.stdin) texto += parte;
const { materias, buscas } = JSON.parse(texto);
const sumario = s.organizar(materias);
console.log(JSON.stringify({ sumario, buscas: buscas.map((b) => s.filtrar(sumario, b)) }));
"""


@pytest.fixture(scope="module")
def saida(tmp_path_factory):
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    pasta = tmp_path_factory.mktemp("web")
    shutil.copy(WEB / "sumario.js", pasta)
    (pasta / "package.json").write_text('{"type": "module"}')
    (pasta / "roteiro.js").write_text(ROTEIRO, encoding="utf-8")
    execucao = subprocess.run([node, pasta / "roteiro.js", (pasta / "sumario.js").as_uri()], input=json.dumps({"materias": MATERIAS, "buscas": BUSCAS}),
                              capture_output=True, text=True, timeout=30)
    assert execucao.returncode == 0, execucao.stderr
    return json.loads(execucao.stdout)


def calculos(sumario):
    return [c for m in sumario for t in m["temas"] for c in t["calculos"]]


def test_todos_os_calculos_numerados(saida):
    lista = calculos(saida["sumario"])
    assert {c["destino"] for c in lista} == {f"#{m['id']}/{c['rota']}" for m in MATERIAS for c in m["calculos"]}
    assert len({c["numero"] for c in lista}) == len(lista)
    assert lista[0]["numero"] == "1.1.1"


def test_atalhos_das_opcoes_existem(saida):
    catalogo = {f"#{m['id']}/{c['rota']}": c for m in MATERIAS for c in m["calculos"]}
    for calculo in calculos(saida["sumario"]):
        campos = catalogo[calculo["destino"]]["campos"]
        escolha = next((c for c in campos if c["tipo"] == "escolha"), None)
        for opcao in calculo["opcoes"]:
            valor = opcao["destino"].removeprefix(calculo["destino"] + "/")
            assert valor in [v for v, _ in escolha["opcoes"] + escolha.get("botoes", [])]


def test_busca_por_video_mostra_os_calculos_que_tem_video(saida):
    com_video = {f"#{m['id']}/{c['rota']}" for m in MATERIAS for c in m["calculos"] if "animacao" in c}
    assert {c["destino"] for c in calculos(saida["buscas"][BUSCAS.index("vídeo")])} == com_video
    assert {c["destino"] for c in calculos(saida["sumario"]) if c["video"]} == com_video


def test_apelidos_sao_de_calculos_que_existem():
    texto = (WEB / "sumario.js").read_text(encoding="utf-8")
    bloco = texto[texto.index("const APELIDOS"):texto.index("};", texto.index("const APELIDOS"))]
    rotas = {c["rota"] for m in MATERIAS for c in m["calculos"]}
    import re
    assert set(re.findall(r'"([a-z0-9-]+)": "', bloco)) <= rotas


def test_busca(saida):
    achados = {b: [c["titulo"] for c in calculos(s)] for b, s in zip(BUSCAS, saida["buscas"])}
    total = sum(len(m["calculos"]) for m in MATERIAS)
    assert len(achados[""]) == len(achados["  "]) == total
    assert achados["losango"] == ["Geometria plana"]
    assert achados["FUNÇÃO racional"] == achados["funcao racional"] == ["Função racional"]
    assert "Equação do 2º grau" in achados["bhaskara"]
    assert achados["torque"] == ["Equilíbrio de uma alavanca"]
    assert "Triângulo retângulo" in achados["pitagoras"]
    assert achados["juros compostos"] == ["Juros simples e compostos"]
    assert len(achados["genética"]) >= len(MATERIAS[3]["calculos"])
    assert achados["xyz"] == []
    # A busca por uma opção mostra só ela, com o atalho.
    losango = calculos(saida["buscas"][BUSCAS.index("losango")])[0]
    assert [o["destino"] for o in losango["opcoes"]] == ["#matematica/geometria-plana/losango"]
