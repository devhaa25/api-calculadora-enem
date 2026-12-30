"""Garante que os exemplos de Matemática cubram cada opção e usem números fáceis de conferir."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)
CATALOGO = json.loads((Path(__file__).parent.parent / "app/web/calculos.json").read_text(encoding="utf-8"))
CALCULOS = {c["rota"]: c for m in CATALOGO if m["id"] == "matematica" for c in m["calculos"]}

# Entradas que podem ser decimais: a API recebe probabilidades de 0 a 1.
DECIMAIS = {
    "probabilidade-de-eventos": {"p_a", "p_b", "p_ab"},
    "probabilidade-binomial": {"p"},
}


def escolha_principal(calculo):
    """O primeiro campo de escolha é o que decide a fórmula e os campos da tela."""
    return next((c for c in calculo["campos"] if c["tipo"] == "escolha"), None)


def exemplos_de(calculo):
    """Todos os exemplos, com a opção que cada um deve mostrar (None nos tópicos sem escolha)."""
    campo = escolha_principal(calculo)
    if campo is None:
        return [(None, calculo["exemplo"])]
    def folhas(no):
        return [e for dentro in no["opcoes"].values() for e in folhas(dentro)] if "opcoes" in no else [no]

    demais = folhas(calculo.get("exemplos", {"opcoes": {}}))
    return [(e[campo["nome"]], e) for e in [calculo["exemplo"], *demais]]


COM_ESCOLHA = [rota for rota, calculo in CALCULOS.items() if escolha_principal(calculo)]
EXEMPLOS = [(rota, opcao, corpo) for rota, calculo in CALCULOS.items() for opcao, corpo in exemplos_de(calculo)]
IDS = [f"{rota}-{opcao}" if opcao else rota for rota, opcao, _ in EXEMPLOS]


def numeros(valor):
    """Os números de um dado, inclusive dentro de listas e frações."""
    if isinstance(valor, dict):
        valor = list(valor.values())
    if isinstance(valor, list):
        return [n for item in valor for n in numeros(item)]
    return [valor] if isinstance(valor, (int, float)) else []


@pytest.mark.parametrize("rota", COM_ESCOLHA)
def test_toda_opcao_tem_exemplo(rota):
    calculo = CALCULOS[rota]
    campo = escolha_principal(calculo)
    assert calculo["exemplos"]["campo"] == campo["nome"]
    assert {opcao for opcao, _ in exemplos_de(calculo)} == {valor for valor, _ in campo["opcoes"] + campo.get("botoes", [])}


@pytest.mark.parametrize("rota, opcao, corpo", EXEMPLOS, ids=IDS)
def test_exemplo_funciona_na_propria_opcao(rota, opcao, corpo):
    if opcao:
        assert corpo[escolha_principal(CALCULOS[rota])["nome"]] == opcao
    r = cliente.post(f"/matematica/{rota}", json=corpo)
    assert r.status_code == 200, r.text


@pytest.mark.parametrize("rota, opcao, corpo", EXEMPLOS, ids=IDS)
def test_exemplo_so_usa_campos_visiveis(rota, opcao, corpo):
    visiveis = {
        nome for c in CALCULOS[rota]["campos"]
        if "quando" not in c or corpo.get(c["quando"]["campo"]) in c["quando"]["valores"]
        for nome in c.get("nomes") or [c["nome"]]
    }
    assert set(corpo) <= visiveis


@pytest.mark.parametrize("rota, opcao, corpo", EXEMPLOS, ids=IDS)
def test_entradas_inteiras(rota, opcao, corpo):
    for nome, valor in corpo.items():
        if nome not in DECIMAIS.get(rota, set()):
            assert all(n == int(n) for n in numeros(valor)), (nome, valor)
