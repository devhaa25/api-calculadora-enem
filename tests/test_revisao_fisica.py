"""Erros achados na revisão independente de Física. Quase todos os testes falhavam antes da correção; os demais guardam o que não podia mudar."""

import json
import re
import shutil
import subprocess
from math import pi, sqrt
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.comum.validacao import sem_sujeira
from app.main import app

WEB = Path(__file__).parent.parent / "app/web"
cliente = TestClient(app, raise_server_exceptions=False)
FISICA = {c["rota"]: c for m in json.loads((WEB / "calculos.json").read_text(encoding="utf-8")) if m["id"] == "fisica" for c in m["calculos"]}


def pedir(rota, **dados):
    r = cliente.post(rota if rota.startswith("/") else f"/fisica/{rota}", json=dados)
    assert r.status_code == 200, r.text
    return r.json()


def recusar(rota, **dados):
    r = cliente.post(rota if rota.startswith("/") else f"/fisica/{rota}", json=dados)
    assert r.status_code == 422, r.text
    return r.json()["erro"]


def rodar_node(codigo, tmp_path):
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    (tmp_path / "teste.mjs").write_text(codigo, encoding="utf-8")
    execucao = subprocess.run([node, tmp_path / "teste.mjs"], capture_output=True, text=True, timeout=30)
    assert execucao.returncode == 0, execucao.stderr
    return json.loads(execucao.stdout)


# ---------- notação científica: a mantissa é a resposta ----------

@pytest.mark.parametrize("valor, resultado", [
    (299792458, "2,99792458·10^8; Ordem de grandeza: 10^8"),
    (149600000, "1,496·10^8; Ordem de grandeza: 10^8"),
    (6.02e23, "6,02·10^23; Ordem de grandeza: 10^24"),
    (-0.00045, "-4,5·10^-4; Ordem de grandeza: 10^-3"),
])
def test_notacao_cientifica_com_todos_os_algarismos(valor, resultado):
    r = pedir("notacao-cientifica", valor=valor)
    assert r["resultado"] == resultado
    assert r["passos"][1].endswith(f" = {resultado.split(';')[0]}")
    assert "1 ≤ |a| < 10" in r["formula"]


def test_tela_nao_arredonda_a_notacao_cientifica(tmp_path):
    assert FISICA["notacao-cientifica"]["sem_arredondar"] is True
    codigo = (WEB / "app.js").read_text(encoding="utf-8")
    assert "pedido.calculo.sem_arredondar" in codigo
    funcao = codigo[codigo.index("function blocoResultado"):codigo.index("// O valor depois de cada aumento")]
    saida = rodar_node(f"""
import {{ arredondar }} from "{(WEB / 'arredondar.js').as_uri()}";
const separarLinhas = (t) => t.split("; "), montarFormula = (t) => [t], avisoArredondado = () => "arredondado";
const criar = (tag, a, ...filhos) => ({{ filhos, replaceChildren(...f) {{ this.filhos = f; }} }});
{funcao}
const ver = (exato) => blocoResultado({{ resultado: "1,496·10^8" }}, true, exato).filhos[0].filhos;
console.log(JSON.stringify([ver(true), ver(false)]));
""", tmp_path)
    assert saida == [["1,496·10^8"], ["1,5·10^8", "arredondado"]]


# ---------- limites dos números ----------

@pytest.mark.parametrize("rota, dados, campo, valor", [
    ("ondas", {"v": 3e8, "f": 6e14}, "lambda_", 5e-7),
    ("gravitacao", {"m1": 6, "m2": 7.35e22, "d": 384}, "f", 66.7 * 6 * 7.35e22 / 384**2),
    ("gravitacao", {"m1": 6, "f": 1.99e20, "d": 384}, "m2", 1.99e20 * 384**2 / (66.7 * 6)),
    ("leis-de-kepler", {"r1": 1.5e11, "t1": 1, "r2": 1.43e12}, "t2", (143 / 15) ** 1.5),
])
def test_valores_grandes_de_exercicios_comuns(rota, dados, campo, valor):
    assert pedir(rota, **dados)["valores"][campo] == pytest.approx(valor)


@pytest.mark.parametrize("rota, dados, trechos", [
    ("velocidade-media", {"d": 1e13, "t": 1}, ["Confira: deslocamento.", "entre -10^12 e 10^12"]),
    ("notacao-cientifica", {"valor": 1e31}, ["Confira: número.", "entre -10^30 e 10^30"]),
    ("resistores", {"resistores": [1, 1e13], "associacao": "serie"}, ["Confira: resistências.", "entre -10^12 e 10^12"]),
    ("cordas-e-tubos", {"tipo": "corda", "comprimento": 1, "harmonico": 2.5}, ["Confira: harmônico.", "Use um número inteiro."]),
    ("gerador-real", {"fem": 12, "resistencia_interna": 0, "resistencia_externa": 5}, ["'resistência interna' deve ser maior que zero"]),
    ("espelhos-e-lentes", {"foco": 20, "objeto": -10}, ["'distância do objeto' deve ser maior que zero"]),
    ("/quimica/quantidade-de-materia", {"formula": "H2O", "massa": -1}, ["'massa' deve ser maior que zero"]),
    ("/genetica/pcr", {"ciclos": 100}, ["Confira: "]),
])
def test_mensagens_com_o_nome_da_tela(rota, dados, trechos):
    erro = recusar(rota, **dados)
    assert all(t in erro for t in trechos), erro


def test_massa_do_eletron():
    assert pedir("segunda-lei-newton", forca=9.1e-19, massa=9.1e-31)["valores"]["aceleracao"] == pytest.approx(1e12)
    assert pedir("segunda-lei-newton", forca=9.1e-19, massa=9.1e-31)["passos"][1] == "a = F / m = 9,1·10^-19 / (9,1·10^-31)"
    assert pedir("aceleracao-da-gravidade", massa=6, raio=6.4, corpo=9.1e-31)["valores"]["peso"] == pytest.approx(8.8912e-30, rel=1e-4)


def test_pequeno_demais_nao_e_chamado_de_zero():
    assert "pequeno demais" in recusar("lei-de-ohm", tensao=12, resistencia=1e-13)


@pytest.mark.parametrize("rota, dados", [
    ("porcentagem-em-massa", {"m1": 300, "m": 200}), ("porcentagem-em-massa", {"p": 120, "m": 200}),
    ("partes-por-milhao", {"m1": 3e6, "m": 2}), ("partes-por-milhao", {"c": 2e6, "m": 2}),
])
def test_parte_maior_que_o_total(rota, dados):
    assert recusar(f"/quimica/{rota}", **dados) == "A parte não pode ser maior que o total."


def test_parte_igual_ao_total():
    assert pedir("/quimica/porcentagem-em-massa", m1=0.3, m=0.3)["resultado"] == "p = 100 %"


# ---------- sinais ----------

@pytest.mark.parametrize("rota, dados, resultado", [
    ("velocidade-media", {"d": 0, "t": 10}, "v = 0 m/s"), ("velocidade-media", {"d": -100, "t": 10}, "v = -10 m/s"),
    ("velocidade-media", {"v": -5, "d": -100}, "Δt = 20 s"),
    ("energia-cinetica", {"m": 2, "v": 0}, "Ec = 0 J"), ("energia-cinetica", {"m": 2, "v": -10}, "Ec = 100 J"),
    ("energia-cinetica", {"m": 2, "e": 0}, "v = 0 m/s"),
    ("energia-potencial", {"m": 2, "h": 0}, "Ep = 0 J"), ("energia-potencial", {"m": 2, "h": -3}, "Ep = -60 J"),
])
def test_zero_e_negativos_validos(rota, dados, resultado):
    assert pedir(rota, **dados)["resultado"] == resultado


@pytest.mark.parametrize("dados", [{"d": 100, "v": -5}, {"d": 100, "t": 0}, {"d": 0, "v": 0}])
def test_velocidade_media_sem_sentido(dados):
    recusar("velocidade-media", **dados)


def test_energia_cinetica_nunca_e_negativa():
    recusar("energia-cinetica", m=2, e=-5)


def test_carga_negativa_explica_o_modulo():
    assert "Use o módulo da carga, sem o sinal." in recusar("lei-de-coulomb", q1=2e-6, q2=-3e-6, d=0.3)


# ---------- sujeira do ponto flutuante ----------

@pytest.mark.parametrize("rota, dados, trecho", [
    ("bloco", {"massa": 2, "angulo": 30, "forca": 10, "atrito": 0.2}, "F - Px = 10 - 10 = 0 N"),
    ("bloco", {"massa": 2, "angulo": 30, "forca": 10}, "F - Px = 10 - 10 = 0 N"),
    ("energia-mecanica", {"massa": 2, "h0": 0.1, "v": 1.4, "g": 9.8}, "h = 0 m"),
    ("muv", {"v0": -24, "t": 6.9, "d": -165.6}, "a = 0 m/s²"),
    ("colisao", {"m1": 4.5, "v1": 1.7, "m2": 4.5, "v2": -5.1, "restituicao": 0.5}, "v₂' = 0 m/s"),
    ("centro-de-massa", {"massas": [1, 1, 0.1], "xs": [0.1, 0.2, -3]}, "x do centro de massa = 0"),
    ("equilibrio-termico", {"m1": 3.2, "c1": 0.3, "t1": 20.1, "m2": 5.3, "c2": 0.7, "t2": 20.1}, "Calor trocado: 0 cal"),
    ("energia-do-foton", {"frequencia": 1e15, "trabalho": 4.14}, "Não arranca elétrons"),
])
def test_zero_sai_como_zero(rota, dados, trecho):
    r = pedir(rota, **dados)
    tudo = "\n".join([r["resultado"], *r["passos"]])
    assert trecho in tudo
    assert not re.search(r"\d·10\^-1[5-8]\b", tudo.replace("4,14·10^-15", "").replace("·1,6·10^-19", ""))


def test_sem_sujeira_preserva_valores_pequenos_de_verdade():
    assert sem_sujeira(0.1 + 0.2 - 0.3, 0.3, 0.3) == 0
    assert sem_sujeira(1e-15, 2e-15, 1e-15) == 1e-15


# ---------- textos e passos ----------

def test_capacitores_nao_contradizem_os_resistores():
    for associacao in ("serie", "paralelo"):
        explicacao = pedir("associacao-de-capacitores", capacitancias=[2, 4], associacao=associacao)["explicacao"]
        assert "É o contrário" not in explicacao and "A conta é a inversa" in explicacao


def test_gravitacao_com_sinal_de_vezes_na_potencia():
    r = pedir("gravitacao", f=700, m2=70, d=6.4)
    assert r["resultado"] == "M = 6,14093·10^24 kg" and r["dados"]["d"] == "6,4·10^6 m"


def test_doppler_parado():
    passo = pedir("efeito-doppler", frequencia=400)["passos"][0]
    assert "não muda" in passo and "aumenta" not in passo
    assert "aumenta" in pedir("efeito-doppler", frequencia=400, observador=10)["passos"][0]


@pytest.mark.parametrize("movimento", ["fonte_atras", "ouvinte_atras"])
def test_doppler_no_mesmo_sentido(movimento):
    """Um atrás do outro: com a mesma velocidade, nada muda; se a distância diminui, o som fica mais agudo."""
    def efeito(fonte, observador):
        return pedir("efeito-doppler", frequencia=310, fonte=fonte, observador=observador, movimento=movimento)["resultado"]
    for v in (0, 7, 33.3, 120):
        assert "igual ao emitido" in efeito(v, v)
    rapido_atras, lento_atras = ((30, 10), (10, 30)) if movimento == "fonte_atras" else ((10, 30), (30, 10))
    assert "mais agudo" in efeito(*rapido_atras) and "mais grave" in efeito(*lento_atras)


def test_maquina_impossivel_aparece_no_resultado():
    assert "Máquina impossível" in pedir("maquina-termica", calor_quente=1000, trabalho=500, t_quente=500, t_fria=300)["resultado"]
    assert "impossível" not in pedir("maquina-termica", calor_quente=1000, trabalho=400, t_quente=500, t_fria=300)["resultado"]


def test_refracao_explica_cada_caso():
    assert "Nenhum ângulo tem seno maior que 1" in pedir("refracao", n1=1.5, n2=1, angulo=60)["passos"][-1]
    for dados in ({"n1": 1, "n2": 1.5, "angulo": 0}, {"n1": 1.5, "n2": 1.5, "angulo": 30}):
        assert "não desvia" in pedir("refracao", **dados)["explicacao"]


def test_colisao_mostra_a_conta():
    passos = pedir("colisao", m1=2, v1=6, m2=4)["passos"]
    assert "(12 - 4·6) / 6 = -2 m/s" in passos[2]
    assert passos[3] == "v₂' = v₁' + e·(v₁ - v₂) = -2 + 6 = 4 m/s"


def test_equilibrio_mostra_a_conta_e_recusa_o_impossivel():
    dados = {"m1": 200, "c1": 1, "t1": 80, "m2": 300, "c2": 1, "t2": 20}
    assert "= 200·(44 - 80) = -7200 cal" in " ".join(pedir("equilibrio-termico", **dados)["passos"])
    assert "zero absoluto" in recusar("equilibrio-termico", **dados | {"t1": -500})


def test_energia_eletrica_isola_como_a_formula():
    assert pedir("energia-eletrica", e=82.5, t=15)["passos"][1:] == ["Isolando P: P = 1000·E / t", "P = 1000·82,5 / 15 = 5500 W"]
    assert pedir("energia-eletrica", p=5500, t=15)["passos"][-1] == "E = 5500·15 / 1000 = 82,5 kWh"


def test_potencias_de_10_entre_parenteses():
    assert "R = U / i = 12 / (2·10^-5) = 600000 Ω" in pedir("lei-de-ohm", tensao=12, corrente=2e-5)["passos"]
    passos = pedir("gerador-real", fem=1.5, resistencia_interna=1, resistencia_externa=1e6)["passos"]
    assert any("1·(1,5·10^-6)² =" in p for p in passos)


def test_moveis_parados():
    assert "parados" in recusar("encontro-de-moveis", v1=0, s2=100, v2=0)


def test_textos_do_catalogo():
    textos = {rota: json.dumps(c, ensure_ascii=False) for rota, c in FISICA.items()}
    assert "gira no mesmo astro" not in textos["leis-de-kepler"]
    assert "prolongamentos" in FISICA["espelhos-e-lentes"]["introducao"][0][1]
    assert "cedida" in pedir("calor-latente", m=50, l=80)["explicacao"]


def test_muv_mostra_as_duas_raizes():
    passos = pedir("muv", v0=20, a=-10, d=15)["passos"]
    assert passos.index(next(p for p in passos if p.startswith("v = ±√100"))) < passos.index("v = 10 m/s")


# ---------- lançamentos para baixo e queda livre ----------

@pytest.mark.parametrize("dados, titulo, tempo, alcance", [
    ({"v0": 0, "altura": 20}, "Queda livre", 2, 0),
    ({"v0": 20, "angulo": -30, "altura": 10}, "Lançamento oblíquo para baixo", sqrt(3) - 1, 30 - 10 * sqrt(3)),
    ({"v0": 15, "angulo": -90, "altura": 20}, "Lançamento vertical para baixo", 1, 0),
])
def test_lancamento_para_baixo(dados, titulo, tempo, alcance):
    r = pedir("lancamento", **dados)
    assert r["titulo"] == titulo
    assert (r["valores"]["tempo"], r["valores"]["alcance"]) == pytest.approx((tempo, alcance))
    assert r["valores"]["altura_maxima"] == dados["altura"]


@pytest.mark.parametrize("dados", [{"v0": 0}, {"v0": 10, "angulo": -30}, {"v0": 10, "angulo": -91, "altura": 5}, {"v0": -10, "altura": 5}])
def test_lancamento_recusado(dados):
    recusar("lancamento", **dados)


# ---------- legendas dos desenhos ----------

def test_legendas(tmp_path):
    saida = rodar_node(f"""
class No {{ constructor(t) {{ this.tagName = t; this.f = []; }} setAttribute() {{}} append(...f) {{ this.f.push(...f); }}
  get texto() {{ return this.f.map((x) => (typeof x === "string" ? x : x.texto)).join(" "); }} }}
globalThis.document = {{ createElementNS: (_, t) => new No(t), createElement: (t) => new No(t) }};
globalThis.matchMedia = () => ({{ matches: false }});
const {{ FUNCOES, DESENHOS }} = await import("{(WEB / 'graficos_fisica.js').as_uri()}");
const potencial = (q) => FUNCOES["potencial-eletrico"]({{}}, {{ k: 9e9, q, d: 2 }}).notas[0];
const queda = FUNCOES.lancamento({{ v0: 0, altura: 20 }}, {{ tempo: 2, alcance: 0, altura_maxima: 20 }}, 2);
console.log(JSON.stringify([potencial(-4e-6), potencial(4e-6), DESENHOS.alavanca({{}}, {{ f1: 1, f2: 1, d1: 2, d2: 2 }}).texto,
  DESENHOS.colisao({{ m1: 2, v1: 3, m2: 2, v2: -3 }}, {{ v1: 0, v2: 0 }}).texto, queda.notas[0], queda.pontos[0].papeis]));
""", tmp_path)
    negativo, positivo, alavanca, colisao, queda, papeis = saida
    assert "sem o sinal" in negativo and "sem o sinal" not in positivo
    assert "é sempre a maior" not in alavanca
    assert "param juntos" in colisao
    assert "desce em linha reta" in queda and papeis == ["lançamento", "altura máxima"]
