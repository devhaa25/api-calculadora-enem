"""Garante que os cálculos no modelo simples tenham subtítulo curto e uma informação por linha."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)
MATERIAS = json.loads((Path(__file__).parent.parent / "app/web/calculos.json").read_text(encoding="utf-8"))
SIMPLES = {f"/{m['id']}/{c['rota']}": c for m in MATERIAS for c in m["calculos"] if c.get("formato") == "simples"}


def separar_linhas(texto):
    """O mesmo corte de separarLinhas, em app/web/variavel.js: "; " fora de parênteses, colchetes e chaves."""
    linhas, nivel, i = [""], 0, 0
    while i < len(texto):
        if texto[i] in "([{":
            nivel += 1
        elif texto[i] in ")]}":
            nivel = max(0, nivel - 1)
        if nivel == 0 and texto.startswith("; ", i):
            linhas.append("")
            i += 2
        else:
            linhas[-1] += texto[i]
            i += 1
    return linhas


def exemplos(calculo):
    """O exemplo principal e os de cada opção, quando existem."""
    def folhas(no):
        return [e for dentro in no["opcoes"].values() for e in folhas(dentro)] if "opcoes" in no else [no]

    return [calculo["exemplo"], *folhas(calculo.get("exemplos", {"opcoes": {}}))]


def test_corte_das_linhas():
    assert separar_linhas("x₁ = 3; x₂ = 2") == ["x₁ = 3", "x₂ = 2"]
    assert separar_linhas("M = (2,5; 4); imagem = [-2; 4]") == ["M = (2,5; 4)", "imagem = [-2; 4]"]


def test_topicos_na_formula_de_matematica_sao_simples():
    for materia in MATERIAS:
        if materia["id"] == "matematica":
            for calculo in materia["calculos"]:
                assert "na_formula" not in calculo or calculo.get("formato") == "simples", calculo["rota"]


@pytest.mark.parametrize("rota", SIMPLES)
def test_introducao_curta(rota):
    introducao = SIMPLES[rota].get("introducao", [])
    # A calculadora estatística mostra seis medidas de uma vez, e cada uma precisa da sua definição.
    assert 1 <= len(introducao) <= (6 if rota.endswith("/estatistica") else 3)
    for termo, definicao in introducao:
        assert termo.endswith(":")
        assert definicao.endswith(".") and len(definicao) <= 90, definicao


@pytest.mark.parametrize("rota", SIMPLES)
def test_linhas_do_resultado(rota):
    for exemplo in exemplos(SIMPLES[rota]):
        r = cliente.post(rota, json=exemplo)
        assert r.status_code == 200, r.text
        for texto in (r.json()["resultado"], r.json()["formula"]):
            assert all(linha.strip() for linha in separar_linhas(texto)), texto
