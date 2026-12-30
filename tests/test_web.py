"""Garante que a interface e a API descrevam os mesmos cálculos."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)
MATERIAS = json.loads((Path(__file__).parent.parent / "app/web/calculos.json").read_text(encoding="utf-8"))
CALCULOS = {f"/{m['id']}/{c['rota']}": c for m in MATERIAS for c in m["calculos"]}
ESPEC = app.openapi()


@pytest.mark.parametrize("arquivo", ["/", "/app.js", "/numeros.js", "/estilo.css", "/calculos.json", "/docs"])
def test_arquivos_servidos(arquivo):
    assert cliente.get(arquivo).status_code == 200


def test_todas_as_rotas_estao_na_interface():
    assert set(CALCULOS) == set(ESPEC["paths"])


@pytest.mark.parametrize("rota", CALCULOS)
def test_campos_e_exemplo(rota):
    ref = ESPEC["paths"][rota]["post"]["requestBody"]["content"]["application/json"]["schema"]["$ref"]
    esquema = ESPEC["components"]["schemas"][ref.split("/")[-1]]
    campos = CALCULOS[rota]["campos"]
    assert {c["nome"] for c in campos} == set(esquema["properties"])
    assert {c["nome"] for c in campos if c["obrigatorio"]} == set(esquema.get("required", []))
    for campo in campos:
        if "padrao" in campo:
            assert esquema["properties"][campo["nome"]]["default"] == campo["padrao"]
    r = cliente.post(rota, json=CALCULOS[rota]["exemplo"])
    assert r.status_code == 200, r.text
