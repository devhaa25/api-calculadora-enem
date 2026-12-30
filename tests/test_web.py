"""Garante que a interface e a API descrevam os mesmos cálculos."""

import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)
MATERIAS = json.loads((Path(__file__).parent.parent / "app/web/calculos.json").read_text(encoding="utf-8"))
CALCULOS = {f"/{m['id']}/{c['rota']}": c for m in MATERIAS for c in m["calculos"]}
ESPEC = app.openapi()


def nomes(campo):
    """O sistema linear preenche dois dados da API em um só campo."""
    return campo.get("nomes") or [campo["nome"]]


@pytest.mark.parametrize("arquivo", ["/", "/app.js", "/numeros.js", "/modelo.js", "/formula.js", "/grades.js", "/lista.js", "/proporcao.js", "/variavel.js", "/divisao.js", "/preencher.js", "/estilo.css", "/calculos.json", "/docs"])
def test_arquivos_servidos(arquivo):
    assert cliente.get(arquivo).status_code == 200


def test_todas_as_rotas_estao_na_interface():
    assert set(CALCULOS) == set(ESPEC["paths"])


@pytest.mark.parametrize("rota", CALCULOS)
def test_campos_e_exemplo(rota):
    ref = ESPEC["paths"][rota]["post"]["requestBody"]["content"]["application/json"]["schema"]["$ref"]
    esquema = ESPEC["components"]["schemas"][ref.split("/")[-1]]
    campos = CALCULOS[rota]["campos"]
    assert {n for c in campos for n in nomes(c)} == set(esquema["properties"])
    assert {n for c in campos if c["obrigatorio"] for n in nomes(c)} == set(esquema.get("required", []))
    for campo in campos:
        if "padrao" in campo:
            assert esquema["properties"][campo["nome"]]["default"] == campo["padrao"]
    r = cliente.post(rota, json=CALCULOS[rota]["exemplo"])
    assert r.status_code == 200, r.text


def test_formula_preenchivel():
    """Em cada opção, todo número pedido ao aluno tem um espaço na fórmula."""
    for rota, calculo in CALCULOS.items():
        if "na_formula" not in calculo:
            continue
        modelo = calculo["modelo"]
        escolha, opcoes = (modelo["campo"], modelo["opcoes"]) if isinstance(modelo, dict) else (None, {None: modelo})
        for opcao, linhas in opcoes.items():
            visiveis = {
                c["nome"] for c in calculo["campos"]
                if c["tipo"] == "numero" and ("quando" not in c or c["quando"]["campo"] != escolha or opcao in c["quando"]["valores"])
            }
            na_formula = set(re.findall(r"\{(\w+):", " ".join(linhas))) & {c["nome"] for c in calculo["campos"] if c["tipo"] == "numero"}
            assert na_formula == visiveis, (rota, opcao)


def test_exemplos_por_opcao():
    for rota, calculo in CALCULOS.items():
        exemplos = calculo.get("exemplos", {"opcoes": {}})
        for opcao, exemplo in exemplos["opcoes"].items():
            assert exemplo[exemplos["campo"]] == opcao, rota
            assert cliente.post(rota, json=exemplo).status_code == 200, rota


def test_introducoes_e_listas():
    for rota, calculo in CALCULOS.items():
        assert calculo.get("formato", "simples") == "simples", rota
        for termo, texto in calculo.get("introducao", []):
            assert termo.strip() and texto.strip(), rota
        for campo in calculo["campos"]:
            if "itens" in campo:
                assert campo["tipo"] == "lista" and set(campo["itens"]) == {"minimo", "maximo", "nome"}, rota
                limites = campo["itens"]
                assert limites["minimo"] <= len(calculo["exemplo"][campo["nome"]]) <= limites["maximo"], rota


@pytest.mark.parametrize("rota", [r for r, c in CALCULOS.items() if "modelo" in c])
def test_modelo_da_formula(rota):
    calculo = CALCULOS[rota]
    campos = {c["nome"]: c for c in calculo["campos"] if "nome" in c}
    modelo = calculo["modelo"]
    linhas = modelo
    if isinstance(modelo, dict):
        assert set(modelo["opcoes"]) == {valor for valor, _ in campos[modelo["campo"]]["opcoes"]}
        linhas = [linha for opcao in modelo["opcoes"].values() for linha in opcao]
    # O expoente vindo de um campo precisa de parênteses: 2^({n:n}), e não 2^{n:n}.
    assert not re.search(r"\^\{", " ".join(linhas))
    codigos = re.findall(r"\{([^{}]+)\}", " ".join(linhas))
    usados = {c.split(":")[0].lstrip("#") for c in codigos if c[0] != "!"}
    # Estes campos não têm um texto que a tela possa colocar na fórmula.
    assert usados <= {n for n, c in campos.items() if c["tipo"] not in ("marcar", "quantidades")}
    if not any(c[0] == "!" for c in codigos):
        # Todo número pedido ao aluno aparece em alguma parte da fórmula.
        assert usados >= {n for n, c in campos.items() if c["tipo"] in ("numero", "lista", "matriz")}
