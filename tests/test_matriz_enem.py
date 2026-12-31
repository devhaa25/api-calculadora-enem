"""Cálculos criados a partir dos objetos de conhecimento da matriz do ENEM."""

import json
import re
from math import pi
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.fisica.relacoes import RELACOES as FISICA
from app.main import app
from app.matematica.relacoes import RELACOES as MATEMATICA
from app.quimica.formula import contar_atomos
from app.quimica.relacoes import RELACOES as QUIMICA

cliente = TestClient(app, raise_server_exceptions=False)
CATALOGO = json.loads((Path(__file__).parent.parent / "app/web/calculos.json").read_text(encoding="utf-8"))
GRUPOS = {(m["id"], c["rota"]): c["grupo"] for m in CATALOGO for c in m["calculos"]}


def pedir(rota, **dados):
    r = cliente.post(f"/{rota}", json=dados)
    assert r.status_code == 200, r.text
    return r.json()


# rota, dados, parte de "valores" conferida à mão
CASOS = [
    ("matematica/divisao-proporcional", {"total": 600, "pesos": [2, 3, 5], "nomes": ["a", "b", "oi"]}, {"partes": [120, 180, 300]}),
    ("matematica/divisao-proporcional", {"total": 600, "pesos": [2, 3, 6], "nomes": ["a", "b", "c"], "tipo": "inversa"}, {"partes": [300, 200, 100]}),
    ("matematica/divisores", {"numero_inteiro": 360}, {"quantidade": 24, "primo": False}),
    ("matematica/divisores", {"numero_inteiro": 97}, {"quantidade": 2, "primo": True}),
    ("matematica/divisores", {"numero_inteiro": 1}, {"divisores": [1], "primo": False}),
    ("matematica/geometria-plana", {"figura": "poligono", "n": 8, "lado": 2}, {"soma": 1080, "diagonais": 20, "perimetro": 16}),
    ("matematica/geometria-espacial", {"figura": "euler", "vertices": 8, "faces": 6}, {"arestas": 12, "soma_dos_angulos": 2160}),
    ("matematica/geometria-espacial", {"figura": "euler", "arestas": 30, "faces": 12}, {"vertices": 20}),
    ("matematica/estatistica", {"valores": [1, 1, 4], "frequencias": [2, 1, 3]}, {"n": 6, "media": 2.5, "modas": [], "amplitude": 3, "linhas": [[1, 3], [4, 3]]}),
    ("matematica/estatistica", {"valores": [7, 5, 8], "frequencias": [2.5, 2.5, 5]}, {"media": 7, "linhas": [[5, 2.5], [7, 2.5], [8, 5]]}),
    ("matematica/estatistica", {"valores": [9, 2, 2]}, {"mediana": 2, "linhas": [[2, 2], [9, 1]]}),
    ("matematica/estatistica", {"valores": [3, 0, 2, 1], "frequencias": [3, 5, 4, 8]}, {"n": 20, "media": 1.25, "mediana": 1, "modas": [1], "variancia": 0.9875}),
    ("matematica/funcao-racional", {"a": 2, "b": -4, "c": 1, "d": 3, "x": 7}, {"proibido": -3, "assintota_horizontal": 2, "zero": 2, "f_x": 1}),
    ("matematica/reta-por-um-ponto", {"a": 2, "b": -1, "c": 3, "x0": 1, "y0": 4}, {"paralela": [2, -1, 2], "perpendicular": [-1, -2, 9]}),
    ("fisica/notacao-cientifica", {"valor": 0.00045}, {"mantissa": 4.5, "expoente": -4, "ordem": -3}),
    ("fisica/notacao-cientifica", {"valor": -149600000}, {"mantissa": -1.496, "expoente": 8, "ordem": 8}),
    ("fisica/soma-de-vetores", {"a": 3, "b": 4, "angulo": 90}, {"soma": 5, "diferenca": 5}),
    ("fisica/soma-de-vetores", {"a": 5, "b": 5, "angulo": 180}, {"soma": 0, "diferenca": 10}),
    ("fisica/soma-de-vetores", {"a": 5, "b": 5, "angulo": 120}, {"soma": 5, "direcao": 60}),
    ("fisica/decomposicao-de-vetor", {"modulo": 10, "angulo": 90}, {"x": 0, "y": 10}),
    ("fisica/centro-de-massa", {"massas": [1, 3], "xs": [0, 4], "ys": [0, 2]}, {"x": 3, "y": 1.5}),
    ("fisica/aceleracao-da-gravidade", {"massa": 6, "raio": 6, "altitude": 4, "corpo": 10}, {"g": 4.002, "peso": 40.02}),
    ("fisica/leis-de-kepler", {"r1": 1, "t1": 1, "r2": 4}, {"t2": 8}),
    ("fisica/leis-de-kepler", {"r2": 1, "t2": 1, "t1": 27}, {"r1": 9}),
    ("fisica/efeito-doppler", {"frequencia": 310, "fonte": 30}, {"frequencia": 340}),
    ("fisica/efeito-doppler", {"frequencia": 370, "fonte": 30, "movimento": "afastamento"}, {"frequencia": 340}),
    ("fisica/efeito-doppler", {"frequencia": 320, "fonte": 20, "observador": 10, "movimento": "fonte_atras"}, {"frequencia": 330}),
    ("fisica/efeito-doppler", {"frequencia": 350, "fonte": 10, "observador": 20, "movimento": "ouvinte_atras"}, {"frequencia": 360}),
    ("fisica/cordas-e-tubos", {"tipo": "fechado", "comprimento": 0.85, "harmonico": 3}, {"frequencia": 300}),
    ("fisica/cordas-e-tubos", {"tipo": "aberto", "comprimento": 0.5}, {"frequencia": 340}),
    ("fisica/energia-do-foton", {"comprimento": 400, "trabalho": 2.3}, {"energia_ev": 3.105, "cinetica_ev": 0.805}),
    ("fisica/energia-do-foton", {"frequencia": 1e14, "trabalho": 2.3}, {"cinetica_ev": None}),
    ("fisica/associacao-de-capacitores", {"capacitancias": [6, 3], "associacao": "serie", "tensao": 12}, {"equivalente": 2, "carga": 24}),
    ("fisica/associacao-de-capacitores", {"capacitancias": [6, 3], "associacao": "paralelo"}, {"equivalente": 9}),
    ("quimica/mistura-de-gases", {"quantidades": [2, 3, 5], "pressao": 4}, {"parciais": [0.8, 1.2, 2]}),
    ("quimica/massa-atomica", {"massas": [35, 37], "abundancias": [75, 25]}, {"massa_atomica": 35.5}),
    ("quimica/formula-ionica", {"cation": "Al", "anion": "SO4"}, {"formula": "Al2(SO4)3"}),
    ("quimica/formula-ionica", {"cation": "Ca", "anion": "O"}, {"formula": "CaO"}),
    ("quimica/formula-ionica", {"cation": "NH4", "anion": "SO4"}, {"formula": "(NH4)2SO4"}),
    ("quimica/formula-ionica", {"cation": "Fe3", "anion": "Cl"}, {"formula": "FeCl3", "nome": "cloreto de ferro(III)"}),
    ("quimica/solubilidade", {"coeficiente": 36, "agua": 200, "soluto": 80}, {"maximo": 72, "corpo_de_fundo": 8}),
    ("quimica/solubilidade", {"coeficiente": 36, "agua": 200, "soluto": 50}, {"ainda_dissolve": 22, "corpo_de_fundo": 0}),
    ("quimica/energia-de-ativacao", {"reagentes": 50, "complexo": 120, "produtos": 20, "com_catalisador": 90}, {"ea": 70, "dh": -30, "ea_inversa": 100, "ea_catalisada": 40}),
    ("quimica/compostos-organicos", {"funcao": "alcool", "carbonos": 2}, {"nome": "etanol", "formula": "C2H6O", "estrutura": "CH3-CH2-OH"}),
    ("quimica/compostos-organicos", {"funcao": "acido", "carbonos": 2}, {"nome": "ácido etanoico", "formula": "C2H4O2"}),
    ("genetica/divisao-celular", {"cromossomos": 46, "tipo": "mitose"}, {"celulas": 2, "cromossomos": 46}),
    ("genetica/divisao-celular", {"cromossomos": 46, "tipo": "meiose"}, {"celulas": 4, "cromossomos": 23, "dna_apos_duplicacao": 92}),
    ("genetica/pcr", {"ciclos": 30}, {"moleculas": 2**30}),
    ("genetica/mutacao-genica", {"original": "GAG AAA", "mutada": "GTG AAA"}, {"tipo": "Mutação de sentido trocado", "mutada": ["Val", "Lis"]}),
    ("genetica/mutacao-genica", {"original": "GAG", "mutada": "GAA"}, {"tipo": "Mutação silenciosa"}),
    ("genetica/mutacao-genica", {"original": "AUGUACAAA", "mutada": "AUGUAAAAA"}, {"tipo": "Mutação sem sentido"}),
    ("genetica/mutacao-genica", {"original": "AUGUAAAAA", "mutada": "AUGUACAAA"}, {"tipo": "Perda do códon de parada"}),
    ("genetica/mutacao-genica", {"original": "AUGUACAAA", "mutada": "AUGACAAA"}, {"tipo": "Deleção com mudança da fase de leitura"}),
    ("genetica/teste-de-paternidade", {"mae": [2, 5], "filho": [2, 4], "suposto_pai": [4, 7]}, {"situacao": "compativel"}),
    ("genetica/teste-de-paternidade", {"mae": [2, 5], "filho": [2, 4], "suposto_pai": [3, 7]}, {"situacao": "excluida", "ausentes": [4]}),
    ("genetica/teste-de-paternidade", {"mae": [2, 5], "filho": [2, 5], "suposto_pai": [3]}, {"situacao": "inconclusivo"}),
    ("genetica/aconselhamento-genetico", {"mae": "irmao_afetado", "pai": "irmao_afetado"}, {"afetado": 1 / 9}),
    ("genetica/aconselhamento-genetico", {"mae": "portador", "pai": "portador"}, {"afetado": 1 / 4, "portador": 1 / 2}),
    ("genetica/aconselhamento-genetico", {"mae": "afetado", "pai": "sem_historico"}, {"afetado": 0, "portador": 1}),
]


@pytest.mark.parametrize("rota, dados, esperado", CASOS)
def test_exercicios(rota, dados, esperado):
    valores = pedir(rota, **dados)["valores"]
    for nome, certo in esperado.items():
        if isinstance(certo, (int, float)) and not isinstance(certo, bool):
            assert valores[nome] == pytest.approx(certo, abs=1e-9), nome
        elif isinstance(certo, list) and certo and isinstance(certo[0], (int, float)):
            assert valores[nome] == pytest.approx(certo), nome
        else:
            assert valores[nome] == certo, nome


@pytest.mark.parametrize("figura, medidas, volume, area", [
    ("prisma_triangular", {"lado": 2, "altura": 5}, 5 * 3**0.5, 2 * 3**0.5 + 30),
    ("prisma_hexagonal", {"lado": 2, "altura": 5}, 30 * 3**0.5, 12 * 3**0.5 + 60),
    ("tronco_de_cone", {"raio": 5, "raio_menor": 2, "altura": 4}, 52 * pi, 64 * pi),
])
def test_solidos_novos(figura, medidas, volume, area):
    valores = pedir("matematica/geometria-espacial", figura=figura, **medidas)["valores"]
    assert (valores["Volume"], valores["Área total"]) == pytest.approx((volume, area))


MEDIDAS = {"h": 5, "a": 3, "b": 4, "altura": 2.4, "m": 1.8, "n": 3.2, "angulo": 36.86989764584402}


@pytest.mark.parametrize("par", [(x, y) for i, x in enumerate(MEDIDAS) for y in list(MEDIDAS)[i + 1:]])
def test_triangulo_retangulo_com_qualquer_par(par):
    valores = pedir("matematica/triangulo-retangulo", **{k: MEDIDAS[k] for k in par})["valores"]
    if set(par) == {"h", "altura"}:  # não dá para saber qual projeção é a maior
        assert sorted([valores["m"], valores["n"]]) == pytest.approx([1.8, 3.2])
        assert sorted([valores["a"], valores["b"]]) == pytest.approx([3, 4])
    else:
        assert valores == pytest.approx(MEDIDAS)


@pytest.mark.parametrize("funcao", ["alcano", "alceno", "alcino", "alcool", "aldeido", "cetona", "acido", "amina", "amida"])
def test_estrutura_tem_os_atomos_da_formula(funcao):
    for carbonos in range(3, 11):
        valores = pedir("quimica/compostos-organicos", funcao=funcao, carbonos=carbonos)["valores"]
        estrutura = re.sub(r"[-=≡]", "", valores["estrutura"])
        assert contar_atomos(estrutura) == contar_atomos(valores["formula"]), valores


def test_hidrolise():
    basica = pedir("quimica/hidrolise-de-sais", origem="acido_fraco", constante=1e-5, molaridade=0.1)["valores"]["ph"]
    acida = pedir("quimica/hidrolise-de-sais", origem="base_fraca", constante=1e-5, molaridade=0.1)["valores"]["ph"]
    assert (basica, acida) == pytest.approx((9, 5), abs=0.01)


def test_combustiveis():
    r = pedir("quimica/combustiveis", formula1="H2", entalpia1=-286, formula2="CH4", entalpia2=890)
    hidrogenio, metano = r["valores"]["combustiveis"]
    assert hidrogenio["energia_por_grama"] == pytest.approx(286 / 2.016, rel=1e-3)
    assert hidrogenio["co2_por_mj"] == 0
    assert metano["co2_por_mj"] == pytest.approx(44.01 / 0.89, rel=1e-3)


@pytest.mark.parametrize("rota, dados", [
    ("matematica/divisao-proporcional", {"total": 10, "pesos": [1, 0], "nomes": ["a", "b"]}),
    ("matematica/divisao-proporcional", {"total": 10, "pesos": [1, 2], "nomes": ["a", "a"]}),
    ("matematica/divisao-proporcional", {"total": 10, "pesos": [1, 2], "nomes": ["a", "2b"]}),
    ("matematica/divisores", {"numero_inteiro": 0}),
    ("matematica/geometria-espacial", {"figura": "euler", "vertices": 1, "faces": 2}),
    ("matematica/geometria-plana", {"figura": "poligono", "lado": 2}),
    ("matematica/triangulo-retangulo", {"h": 3, "a": 4}),
    ("matematica/triangulo-retangulo", {"h": 5, "altura": 4}),
    ("matematica/triangulo-retangulo", {"a": 2, "altura": 3}),
    ("matematica/estatistica", {"valores": [1, 2], "frequencias": [2]}),
    ("matematica/estatistica", {"valores": [1, 2], "frequencias": [0, 0]}),
    ("matematica/funcao-racional", {"a": 1, "b": 2, "c": 2, "d": 4}),
    ("matematica/funcao-racional", {"a": 1, "b": 0, "c": 1, "d": -3, "x": 3}),
    ("matematica/reta-por-um-ponto", {"a": 0, "b": 0, "c": 1, "x0": 1, "y0": 1}),
    ("matematica/geometria-espacial", {"figura": "tronco_de_cone", "raio": 2, "raio_menor": 3, "altura": 1}),
    ("fisica/notacao-cientifica", {"valor": 0}),
    ("fisica/efeito-doppler", {"frequencia": 100, "fonte": 340}),
    ("fisica/cordas-e-tubos", {"tipo": "fechado", "comprimento": 1, "harmonico": 2}),
    ("fisica/leis-de-kepler", {"r1": 1, "t1": 1}),
    ("fisica/centro-de-massa", {"massas": [1, 2], "xs": [1]}),
    ("quimica/massa-atomica", {"massas": [35, 37], "abundancias": [75, 30]}),
    ("quimica/hidrolise-de-sais", {"origem": "acido_fraco", "constante": 1e-3, "molaridade": 1e-3}),
    ("quimica/energia-de-ativacao", {"reagentes": 50, "complexo": 40, "produtos": 20}),
    ("quimica/compostos-organicos", {"funcao": "cetona", "carbonos": 2}),
    ("quimica/combustiveis", {"formula1": "NaCl", "entalpia1": 100}),
    ("genetica/divisao-celular", {"cromossomos": 45, "tipo": "mitose"}),
    ("genetica/mutacao-genica", {"original": "GAG", "mutada": "GAG"}),
    ("genetica/teste-de-paternidade", {"mae": [1], "filho": [2], "suposto_pai": [2]}),
])
def test_dados_invalidos_explicam_o_erro(rota, dados):
    r = cliente.post(f"/{rota}", json=dados)
    assert r.status_code == 422
    assert r.json()["erro"]


@pytest.mark.parametrize("rota, dados", [(r, d) for r, d, _ in CASOS])
@pytest.mark.parametrize("extremo", [1e12, -1e12, 1e-60, 0])
def test_valores_extremos_nao_derrubam_a_api(rota, dados, extremo):
    for nome, valor in dados.items():
        if isinstance(valor, (int, float)):
            assert cliente.post(f"/{rota}", json={**dados, nome: extremo}).status_code in (200, 422), nome
        elif isinstance(valor, list):
            assert cliente.post(f"/{rota}", json={**dados, nome: [extremo] * len(valor)}).status_code in (200, 422), nome


def test_grupos_das_relacoes_iguais_aos_da_interface():
    for rel in MATEMATICA + FISICA + QUIMICA:
        assert GRUPOS[rel.materia, rel.rota] == rel.grupo


def test_divisao_proporcional_mostra_as_fracoes():
    r = cliente.post("/matematica/divisao-proporcional", json={"total": 396, "pesos": [2, 4, 6], "nomes": ["a", "b", "c"]}).json()
    assert r["resultado"] == "a = 66; b = 132; c = 198"
    assert r["passos"][1] == "a / 2 = b / 4 = c / 6 = (a + b + c) / (2 + 4 + 6) = 396 / 12 = 33"
    assert r["passos"][2] == "a / 2 = 33 ⇒ a = 2·33 ⇒ a = 66"
