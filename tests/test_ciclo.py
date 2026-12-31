"""Valores do ciclo trigonométrico interativo (app/web/ciclo.js), conferidos com o Python e com a API."""

import json
import math
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

WEB = Path(__file__).parent.parent / "app/web"
cliente = TestClient(app)
ROTEIRO = """
const c = await import(process.argv.at(-1));
const graus = Array.from({ length: 361 }, (_, i) => i);
console.log(JSON.stringify(graus.map((g) => { const v = c.valoresDe(g); return { ...v, textos: [c.escreverValor("sen", v.seno), c.escreverValor("cos", v.cosseno), c.escreverValor("tg", v.tangente)] }; })));
"""


@pytest.fixture(scope="module")
def ciclo(tmp_path_factory):
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    pasta = tmp_path_factory.mktemp("web")
    for arquivo in WEB.glob("*.js"):
        shutil.copy(arquivo, pasta)
    (pasta / "package.json").write_text('{"type": "module"}')
    (pasta / "roteiro.js").write_text(ROTEIRO, encoding="utf-8")
    execucao = subprocess.run([node, pasta / "roteiro.js", (pasta / "ciclo.js").as_uri()], capture_output=True, text=True, timeout=30)
    assert execucao.returncode == 0, execucao.stderr
    return json.loads(execucao.stdout)


def exato_em_numero(texto):
    """"-√3 / 2" vira -0,866…"""
    sinal = -1 if texto.startswith("-") else 1
    cima, _, baixo = texto.lstrip("-").partition(" / ")
    numero = math.sqrt(int(cima[1:])) if cima.startswith("√") else int(cima)
    return sinal * numero / int(baixo or 1)


def test_todos_os_graus(ciclo):
    for graus, v in enumerate(ciclo):
        t = math.radians(graus)
        assert v["seno"]["valor"] == pytest.approx(math.sin(t), abs=1e-12)
        assert v["cosseno"]["valor"] == pytest.approx(math.cos(t), abs=1e-12)
        if graus in (90, 270):
            assert "tangente" not in v and v["textos"][2] == "tg θ não existe"
        else:
            assert v["tangente"]["valor"] == pytest.approx(math.tan(t), abs=1e-9)
        for nome in ("seno", "cosseno", "tangente"):
            if v.get(nome, {}).get("exato") is not None:
                assert exato_em_numero(v[nome]["exato"]) == pytest.approx(v[nome]["valor"], abs=1e-12), (graus, nome)
        notavel = graus % 30 == 0 or graus % 45 == 0
        assert ("exato" in v["seno"]) == notavel, graus


def test_textos(ciclo):
    assert ciclo[150]["textos"] == ["sen θ = 1 / 2 = 0,5", "cos θ = -√3 / 2 ≈ −0,87", "tg θ = -√3 / 3 ≈ −0,58"]
    assert ciclo[0]["textos"] == ["sen θ = 0", "cos θ = 1", "tg θ = 0"]
    assert ciclo[180]["textos"] == ["sen θ = 0", "cos θ = −1", "tg θ = 0"]
    assert ciclo[10]["textos"][0] == "sen θ ≈ 0,17"


def test_iguais_aos_da_api(ciclo):
    for graus in range(0, 360, 15):
        valores = cliente.post("/matematica/ciclo-trigonometrico", json={"angulo": graus}).json()["valores"]
        assert valores["seno"] == pytest.approx(ciclo[graus]["seno"]["valor"], abs=1e-9)
        assert valores["cosseno"] == pytest.approx(ciclo[graus]["cosseno"]["valor"], abs=1e-9)
