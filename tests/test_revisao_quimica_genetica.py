"""Erros achados na revisão de conteúdo de Química e Genética: cada caso daqui já saiu errado."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)
CALCULOS = {(m["id"], c["rota"]): c for m in json.loads((Path(__file__).parent.parent / "app/web/calculos.json").read_text(encoding="utf-8")) for c in m["calculos"]}


def pedir(rota, **dados):
    resposta = cliente.post(f"/{rota}", json=dados)
    assert resposta.status_code == 200, resposta.text
    return resposta.json()


def recusar(rota, **dados):
    resposta = cliente.post(f"/{rota}", json=dados)
    assert resposta.status_code == 422, resposta.text
    return resposta.json()["erro"]


# ---------- Genética ----------

@pytest.mark.parametrize("tipo, pais, fenotipos, proporcao", [
    # Galinhas: o I esconde o C, mesmo vindo depois no alfabeto.
    ("epistasia_dominante", ("IiCc", "iiCc"), {"I___ (epistático)": "1/2", "iiC_": "3/8", "iicc": "1/8"}, "4 : 3 : 1"),
    ("epistasia_dominante", ("IiCc", "ccIi"), {"I___ (epistático)": "3/4", "iiC_": "1/8", "iicc": "1/8"}, "6 : 1 : 1"),
    # Labrador: ee esconde o B.
    ("epistasia_recessiva", ("EeBb", "Eebb"), {"E_B_": "3/8", "E_bb": "3/8", "ee__ (epistático)": "1/4"}, None),
    ("epistasia_recessiva", ("AaBb", "AaBb"), {"A_B_": "9/16", "A_bb": "3/16", "aa__ (epistático)": "1/4"}, "9 : 3 : 4"),
])
def test_o_primeiro_gene_escrito_esconde_o_outro(tipo, pais, fenotipos, proporcao):
    r = pedir("genetica/interacao-genica", tipo=tipo, genotipo1=pais[0], genotipo2=pais[1])
    assert r["valores"]["fenotipos"] == fenotipos
    assert proporcao is None or f"Proporção {proporcao}" in r["resultado"]
    primeiro = pais[0][0].upper()
    # O quadro de Punnett, os gametas e a explicação seguem a mesma ordem.
    assert all(g[0].upper() == primeiro for g in [*r["valores"]["gametas1"], *r["valores"]["gametas2"], *sum(r["valores"]["quadro"], [])])
    assert f"esconde o efeito do gene {pais[0][2].upper()}" in r["explicacao"]
    assert "Escreva primeiro o gene que esconde o outro" in CALCULOS["genetica", "interacao-genica"]["por_opcao"]["opcoes"][tipo]["instrucao"]


def test_as_leis_de_mendel_continuam_em_ordem_alfabetica():
    assert pedir("genetica/cruzamento", genotipo1="BbAa", genotipo2="AaBb")["dados"] == {"indivíduo 1": "AaBb", "indivíduo 2": "AaBb"}


@pytest.mark.parametrize("original, mutada, tipo", [
    ("AUG UGG", "AUG UGA", "Mutação sem sentido"),
    ("AUG UGG UAU", "AUG UGG UAA", "Mutação sem sentido"),
    ("AUG UAU GGC", "AUG UAA GGC", "Mutação sem sentido"),
    ("AUG UGA", "AUG UGG", "Perda do códon de parada"),
    ("AUG UAU UAA", "AUG CAU UAA", "Mutação de sentido trocado"),
    ("AUG UAA", "AUG UAG", "Mutação silenciosa"),
])
def test_tipos_de_mutacao(original, mutada, tipo):
    r = pedir("genetica/mutacao-genica", original=original, mutada=mutada)
    assert r["valores"]["tipo"] == tipo
    assert not any("→ parada" in p for p in r["passos"])


FORA, PARADA = "fora do trecho traduzido", "Surgiu um códon de parada"


@pytest.mark.parametrize("original, mutada, tem, nao_tem", [
    ("AUGUUUUAAGGG", "AUGUUUUAAGGC", FORA, "degenerado"),
    ("AUGUUU", "AUGUUC", "degenerado", FORA),
    ("AUGUUUUAAGGG", "AUGUUUUAAGG", FORA, "lidos de outra forma"),
    ("AUGUUUGGC", "AUGUAAUUUGGC", PARADA, FORA),
    # A parada já existia: sai um aminoácido, mas ela não é nova.
    ("AUGUUUGGCUAA", "AUGGGCUAA", "continuam alinhados", PARADA),
    ("AUGUUUGGC", "AUGGGC", "continuam alinhados", PARADA),
])
def test_explicacao_da_mutacao(original, mutada, tem, nao_tem):
    passos = " ".join(pedir("genetica/mutacao-genica", original=original, mutada=mutada)["passos"])
    assert tem in passos and nao_tem not in passos


def test_letal_recessivo_tem_um_so_fenotipo():
    r = pedir("genetica/dominancia-e-letais", tipo="letal_recessivo", genotipo1="Bb", genotipo2="Bb")
    assert r["resultado"] == "Genótipos dos sobreviventes: 1/3 BB, 2/3 Bb; Proporção 1 : 2; Todos têm o fenótipo dominante"
    assert r["valores"]["fenotipos"] == {"B_": "1"} and r["valores"]["sobreviventes"] == {"BB": "1/3", "Bb": "2/3"}
    assert "3 : 1" not in r["explicacao"] and "(bb)" in r["explicacao"]
    dominante = pedir("genetica/dominancia-e-letais", tipo="letal_dominante", genotipo1="Bb", genotipo2="Bb")
    assert dominante["valores"]["fenotipos"] == {"Bb": "2/3", "bb": "1/3"} and "(BB)" in dominante["explicacao"]


def test_singular_na_meiose():
    passos = " ".join(pedir("genetica/divisao-celular", tipo="meiose", cromossomos=2)["passos"])
    assert "1 cromossomo duplicado e" in passos and "1 cromossomo e 1 molécula de DNA" in passos


@pytest.mark.parametrize("genotipo", ["Aa", "aa", "aB", "bb"])
def test_abo_recusa_a_e_b_minusculos(genotipo):
    assert "maiúsculos" in recusar("genetica/tipos-sanguineos", mae=genotipo, pai="ii")


# ---------- Química ----------

@pytest.mark.parametrize("origem, constante, molaridade, ph", [
    ("acido_fraco", 1.8e-5, 1e-3, 7.88), ("base_fraca", 1.8e-5, 1e-3, 6.12), ("acido_fraco", 1e-2, 1, 8.0),
])
def test_hidrolise_de_solucoes_diluidas(origem, constante, molaridade, ph):
    r = pedir("quimica/hidrolise-de-sais", origem=origem, constante=constante, molaridade=molaridade)
    assert r["valores"]["ph"] == pytest.approx(ph, abs=0.02)


def test_hidrolise_recusa_com_o_motivo_certo():
    assert "própria água" in recusar("quimica/hidrolise-de-sais", origem="acido_fraco", constante=1e-3, molaridade=1e-3)


@pytest.mark.parametrize("formula", ["OH", "AlO2", "NaO", "Ca(OH)3", "Na3O2", "NH4", "SO4", "SO5", "CN"])
def test_nox_sem_a_carga_nao_inventa_valor(formula):
    assert "informe a carga" in recusar("quimica/nox", formula=formula)


@pytest.mark.parametrize("formula, carga, esperado", [
    ("OH", -1, {"O": "-2", "H": "1"}), ("Na2O2", 0, {"Na": "1", "O": "-1"}), ("KO2", 0, {"K": "1", "O": "-1/2"}),
    ("HCN", 0, {"H": "1", "C": "2", "N": "-3"}), ("CN", -1, {"C": "2", "N": "-3"}), ("K4Fe(CN)6", 0, {"K": "1", "Fe": "2", "C": "2", "N": "-3"}),
    ("Fe(SCN)3", 0, {"Fe": "3", "S": "-2", "C": "4", "N": "-3"}),
    ("SOCl2", 0, {"S": "4", "O": "-2", "Cl": "-1"}), ("COCl2", 0, {"C": "4", "O": "-2", "Cl": "-1"}), ("POCl3", 0, {"P": "5", "O": "-2", "Cl": "-1"}),
    ("ICl", 0, {"I": "1", "Cl": "-1"}), ("CHBr2Cl", 0, {"C": "2", "H": "1", "Br": "-1", "Cl": "-1"}),
    ("Fe(ClO4)2", 0, {"Fe": "2", "Cl": "7", "O": "-2"}), ("Fe(ClO3)3", 0, {"Fe": "3", "Cl": "5", "O": "-2"}), ("NaClO", 0, {"Na": "1", "Cl": "1", "O": "-2"}),
    ("FeCr2O4", 0, {"Fe": "2", "Cr": "3", "O": "-2"}), ("(NH4)2Cr2O7", 0, {"N": "-3", "H": "1", "Cr": "6", "O": "-2"}),
    ("K2S2O8", 0, {"K": "1", "S": "6", "O": "-7/4"}), ("H2SO5", 0, {"H": "1", "S": "6", "O": "-8/5"}), ("CrO5", 0, {"Cr": "6", "O": "-6/5"}),
    ("NH4NO3", 0, {"N do NH4": "-3", "N do NO3": "5", "H": "1", "O": "-2"}),
])
def test_nox(formula, carga, esperado):
    assert pedir("quimica/nox", formula=formula, carga=carga)["valores"] == esperado


def test_massas_dos_livros_estao_na_proporcao_exata():
    def limitante(n2, h2, unidade):
        conhecidos = [{"substancia": "N2", "quantidade": n2, "unidade": unidade}, {"substancia": "H2", "quantidade": h2, "unidade": unidade}]
        return pedir("quimica/estequiometria", equacao="N2 + H2 -> NH3", conhecidos=conhecidos, alvo="NH3")["valores"]["limitante"]

    assert limitante(28, 6, "g") is None
    assert limitante(28, 5.9, "g") == "H2"
    # Em mol não há massa atômica arredondada: qualquer excesso conta.
    assert limitante(1, 3, "mol") is None and limitante(1.005, 3, "mol") == "H2"


@pytest.mark.parametrize("elemento, carga, ressalva", [("Mg", 2, False), ("Sn", 2, False), ("Fe", 2, True), ("Cu", 2, True)])
def test_de_onde_saem_os_eletrons(elemento, carga, ressalva):
    passos = " ".join(pedir("quimica/distribuicao-eletronica", elemento=elemento, carga=carga)["passos"])
    assert "saem da camada mais externa" in passos and ("último subnível preenchido" in passos) == ressalva


@pytest.mark.parametrize("carbonos, nome", [(5, "ciclopentano"), (6, "ciclo-hexano"), (7, "ciclo-heptano"), (8, "ciclo-octano"), (9, "ciclononano")])
def test_hifen_nos_cicloalcanos(carbonos, nome):
    assert pedir("quimica/compostos-organicos", funcao="cicloalcano", carbonos=carbonos)["valores"]["nome"] == nome


@pytest.mark.parametrize("formula", ["CO2", "H2O", "H2O2"])
def test_o_que_nao_queima_nao_e_combustivel(formula):
    assert "não é combustível" in recusar("quimica/combustiveis", formula1=formula, entalpia1=100)


@pytest.mark.parametrize("formula", ["CO", "C", "CH2O2", "H2"])
def test_combustiveis_com_pouco_ou_nenhum_carbono(formula):
    pedir("quimica/combustiveis", formula1=formula, entalpia1=280)


def test_massa_impossivel_e_recusada():
    assert "nêutrons demais" in recusar("quimica/particulas-do-atomo", elemento="H", massa=300)
    assert "nêutrons demais" in recusar("quimica/particulas-do-atomo", elemento="H", neutrons=100)
    assert "nêutrons demais" in recusar("quimica/emissoes-radioativas", elemento="H", massa=300, betas=1)
    for elemento, massa in (("H", 3), ("He", 8), ("U", 238), ("Og", 294)):
        pedir("quimica/particulas-do-atomo", elemento=elemento, massa=massa)


def test_constante_de_velocidade_pequena_e_valida():
    assert pedir("quimica/lei-da-velocidade", k=1e-13, concentracoes=[1], ordens=[1])["valores"]["velocidade"] == pytest.approx(1e-13)
    assert "maior que zero" in recusar("quimica/lei-da-velocidade", k=0, concentracoes=[1], ordens=[1])


def test_textos_corrigidos():
    assert "hidrogenocarbonato de sódio" in pedir("quimica/formula-ionica", cation="Na", anion="HCO3")["resultado"]
    assert "dissolvido em água" in " ".join(pedir("quimica/compostos-organicos", funcao="aldeido", carbonos=1)["passos"])
    assert "a própria água também fornece H⁺" in pedir("quimica/ph", h=1e-8)["explicacao"]
    assert "na forma mais estável, como O₂ e grafite" in CALCULOS["quimica", "termoquimica"]["instrucao"]
    assert "um ácido fraco ou uma base fraca" in str(CALCULOS["quimica", "constante-de-ionizacao"]["introducao"])
    assert "grupo de átomos" in str(CALCULOS["quimica", "particulas-do-atomo"]["introducao"])
    assert "C₁" in recusar("quimica/diluicao", c1=1) and "[H⁺]" in recusar("quimica/ph")
    assert "grau de ionização" in recusar("quimica/constante-de-ionizacao", alfa=0, molaridade=1)


# ---------- desenhos ----------

ROTEIRO = """
globalThis.matchMedia = () => ({ matches: false, addEventListener() {} });
class No {
  constructor() { this.filhos = []; this.atributos = {}; this.classList = { add() {}, remove() {} }; this.style = {}; }
  setAttribute(nome, valor) { this.atributos[nome] = String(valor); }
  append(...nos) { this.filhos.push(...nos); }
  get texto() { return [...Object.values(this.atributos), ...this.filhos.map((f) => f.texto ?? String(f))].join(" "); }
}
globalThis.document = { createElement: () => new No(), createElementNS: () => new No() };
globalThis.window = globalThis;
const { DESENHOS } = await import(process.argv.at(-2));
console.log(JSON.stringify(JSON.parse(process.argv.at(-1)).map(([rota, corpo, valores]) => DESENHOS[rota](corpo, valores).texto)));
"""


def test_legendas_dos_desenhos():
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    corpos = [
        ("dominancia-e-letais", {"tipo": "letal_recessivo", "genotipo1": "Aa", "genotipo2": "Aa"}),
        ("dominancia-e-letais", {"tipo": "letal_dominante", "genotipo1": "Aa", "genotipo2": "Aa"}),
        ("interacao-genica", {"tipo": "epistasia_dominante", "genotipo1": "IiCc", "genotipo2": "iiCc"}),
    ]
    casos = [[rota, corpo, pedir(f"genetica/{rota}", **corpo)["valores"]] for rota, corpo in corpos]
    arquivo = (Path(__file__).parent.parent / "app/web/graficos_genetica.js").as_uri()
    execucao = subprocess.run([node, "--input-type=module", "-", arquivo, json.dumps(casos)], input=ROTEIRO, capture_output=True, encoding="utf-8", timeout=30)
    assert execucao.returncode == 0, execucao.stderr
    recessivo, dominante, epistasia = json.loads(execucao.stdout)
    assert "Chance de cada genótipo" in recessivo and "o fenótipo é um só" in recessivo and "1/3" in recessivo
    assert "Chance de cada fenótipo" in dominante
    assert "I, que esconde o outro gene" in epistasia and "I___" in epistasia and "iiC_" in epistasia
