"""Painel "E se…?" (app/web/explorar.js): as faixas precisam combinar com o catálogo e com a API."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

WEB = Path(__file__).parent.parent / "app/web"
cliente = TestClient(app)
CALCULOS = {
    c["rota"]: (m["id"], c)
    for m in json.loads((WEB / "calculos.json").read_text(encoding="utf-8")) for c in m["calculos"]
}


def todos_os_exemplos(exemplos):
    if "opcoes" in exemplos:
        return [e for opcao in exemplos["opcoes"].values() for e in todos_os_exemplos(opcao)]
    return [exemplos]


@pytest.fixture(scope="module")
def faixas(tmp_path_factory):
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    pasta = tmp_path_factory.mktemp("web")
    for arquivo in WEB.glob("*.js"):
        shutil.copy(arquivo, pasta)
    (pasta / "package.json").write_text('{"type": "module"}')
    (pasta / "roteiro.js").write_text('import { FAIXAS } from "./explorar.js"; console.log(JSON.stringify(FAIXAS));')
    execucao = subprocess.run([node, pasta / "roteiro.js"], capture_output=True, text=True, timeout=30)
    assert execucao.returncode == 0, execucao.stderr
    return json.loads(execucao.stdout)


def test_faixas_apontam_para_campos_numericos(faixas):
    for rota, campos in faixas.items():
        tipos = {d.get("nome"): d["tipo"] for d in CALCULOS[rota][1]["campos"]}
        for campo, (menor, maior, passo) in campos.items():
            assert tipos.get(campo) == "numero", (rota, campo)
            assert menor < maior and passo > 0, (rota, campo)


def test_todo_o_caminho_do_controle_tem_resposta_ou_aviso(faixas):
    """No começo, no meio e no fim de cada controle, a API responde, e a maior parte das posições tem resultado."""
    for rota, campos in faixas.items():
        materia, calculo = CALCULOS[rota]
        exemplos = todos_os_exemplos(calculo["exemplos"]) if calculo.get("exemplos") else [calculo["exemplo"]]
        certos = total = 0
        for exemplo in exemplos:
            for campo, (menor, maior, passo) in campos.items():
                if not isinstance(exemplo.get(campo), (int, float)):
                    continue
                meio = menor + round((maior - menor) / passo / 2) * passo
                for valor in (menor, meio, maior):
                    r = cliente.post(f"/{materia}/{rota}", json={**exemplo, campo: valor})
                    assert r.status_code == 200 or r.json()["erro"], (rota, campo, valor)
                    total += 1
                    certos += r.status_code == 200
        assert total and certos >= total / 2, (rota, certos, total)
