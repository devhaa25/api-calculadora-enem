"""Conversões da tela inicial, que rodam só no navegador."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)
WEB = Path(__file__).parent.parent / "app/web"

# tipo, texto digitado, de, para e o que aparece (ou parte da mensagem de erro).
UNIDADES = [
    ("velocidade", "72", "km/h", "m/s", "72 km/h = 20 m/s"),
    ("velocidade", "20", "m/s", "km/h", "20 m/s = 72 km/h"),
    ("velocidade", "100", "km/h", "m/s", "100 km/h ≈ 27,7777777778 m/s"),
    ("volume", "2,5", "m³", "L", "2,5 m³ = 2500 L"),
    ("volume", "1", "cm³", "mL", "1 cm³ = 1 mL"),
    ("area", "3", "ha", "km²", "3 ha = 0,03 km²"),
    ("area", "1", "m²", "cm²", "1 m² = 10000 cm²"),
    ("comprimento", "5*10^-7", "m", "nm", "5×10⁻⁷ m = 500 nm"),
    ("massa", "3", "@", "kg", "3 @ = 45 kg"),
    ("tempo", "1,5", "h", "min", "1,5 h = 90 min"),
    ("densidade", "2,7", "g/cm³", "kg/m³", "2,7 g/cm³ = 2700 kg/m³"),
    ("pressao", "760", "mmHg", "atm", "760 mmHg = 1 atm"),
    ("pressao", "1", "psi", "Pa", "1 psi ≈ 6894,75729317 Pa"),
    ("pressao", "1", "atm", "psi", "1 atm ≈ 14,6959487755 psi"),
    ("energia", "2", "kWh", "J", "2 kWh = 7200000 J"),
    ("energia", "500", "kcal", "kJ", "500 kcal = 2090 kJ"),
    ("potencia", "2", "cv", "W", "2 cv = 1471 W"),
    ("temperatura", "25", "°C", "K", "25 °C = 298,15 K"),
    ("temperatura", "-40", "°F", "°C", "−40 °F = −40 °C"),
    ("temperatura", "0", "K", "°F", "0 K = −459,67 °F"),
    ("angulo", "60", "°", "rad", "60° ≈ 1,0471975512 rad"),
    ("angulo", "2π/3", "rad", "°", "2π/3 rad = 120°"),
    ("angulo", "-pi/6", "rad", "°", "-pi/6 rad = −30°"),
    ("angulo", "π", "rad", "voltas", "π rad = 0,5 voltas"),
    ("angulo", "0,25", "voltas", "°", "0,25 voltas = 90°"),
    ("massa", "1", "kg", "kg", "1 kg = 1 kg"),
    ("massa", "-1", "kg", "g", "não pode ser negativa"),
    ("temperatura", "-300", "°C", "K", "zero absoluto"),
    ("tempo", "1.500", "min", "h", "Escreva 1500 para milhar"),
    ("tempo", "1.500,5", "min", "min", "1500,5 min = 1500,5 min"),
]
NUMEROS = [
    ("3/8", ["3 / 8", "0,375", "37,5%", "3,75·10^-1"]),
    ("0,375", ["3 / 8", "0,375", "37,5%", "3,75·10^-1"]),
    ("37,5%", ["3 / 8", "0,375", "37,5%", "3,75·10^-1"]),
    ("1/3", ["1 / 3", "≈ 0,333333333333", "≈ 33,3333333333%", "≈ 3,33333333333·10^-1"]),
    ("-0,00045", ["−9 / 20000", "−0,00045", "−0,045%", "−4,5·10^-4"]),
    ("6/3", ["2", "2", "200%", "2·10^0"]),
    ("0", ["0", "0", "0%"]),
    ("149600000", ["149600000", "149600000", "14960000000%", "1,496·10^8"]),
]
ERROS = ["1/0", "abc", "1/2/3", "2*10^99", "1,2,3", "-", "%", "9" * 41]

ROTEIRO = """
const { converter, TIPOS } = await import(process.argv.at(-2));
const tentar = (c) => {
  try { const r = converter(...c); return r.resultado ?? r.formas.map((f) => f[1]); } catch (e) { return e.message; }
};
const tipos = Object.entries(TIPOS).filter(([, t]) => t.unidades).map(([id, t]) => [id, t.unidades.map((u) => u.simbolo)]);
// Toda conversão possível, para garantir que nenhuma falha.
const todas = tipos.flatMap(([id, us]) => us.flatMap((a) => us.map((b) => [id, "300", a, b])));
const falhas = todas.filter((c) => !/ [=≈] /.test(tentar(c)));
console.log(JSON.stringify({ casos: JSON.parse(process.argv.at(-1)).map(tentar), falhas, quantas: todas.length }));
"""


@pytest.fixture(scope="module")
def saida(tmp_path_factory):
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    # O package.json faz o node ler os .js como módulos, igual ao navegador.
    pasta = tmp_path_factory.mktemp("web")
    for nome in ("conversoes.js", "expressao.js"):
        shutil.copy(WEB / nome, pasta)
    (pasta / "package.json").write_text('{"type": "module"}')
    casos = [c[:4] for c in UNIDADES] + [("numero", n) for n, _ in NUMEROS] + [("numero", e) for e in ERROS]
    execucao = subprocess.run(
        [node, "--input-type=module", "-", (pasta / "conversoes.js").as_uri(), json.dumps(casos)],
        input=ROTEIRO, capture_output=True, encoding="utf-8", timeout=30,
    )
    assert execucao.returncode == 0, execucao.stderr
    return json.loads(execucao.stdout)


@pytest.mark.parametrize("indice", range(len(UNIDADES)), ids=["-".join(c[:4]) for c in UNIDADES])
def test_unidades(saida, indice):
    esperado, obtido = UNIDADES[indice][4], saida["casos"][indice]
    assert obtido == esperado if " = " in esperado or " ≈ " in esperado else esperado in obtido


@pytest.mark.parametrize("indice", range(len(NUMEROS)), ids=[n for n, _ in NUMEROS])
def test_formas_do_numero(saida, indice):
    assert saida["casos"][len(UNIDADES) + indice] == NUMEROS[indice][1]


@pytest.mark.parametrize("indice", range(len(ERROS)), ids=[e[:10] for e in ERROS])
def test_entradas_invalidas_explicam_o_erro(saida, indice):
    mensagem = saida["casos"][len(UNIDADES) + len(NUMEROS) + indice]
    assert isinstance(mensagem, str) and mensagem.endswith(".")


def test_todas_as_combinacoes_de_unidades(saida):
    assert saida["quantas"] > 200
    assert saida["falhas"] == []


@pytest.mark.parametrize("arquivo", ["conversor.js", "conversoes.js", "conversor.css"])
def test_arquivos_servidos(arquivo):
    assert cliente.get(f"/{arquivo}").status_code == 200


def test_conversor_fica_abaixo_da_calculadora():
    pagina = cliente.get("/").text
    assert pagina.index('id="abrir-simples"') < pagina.index('id="abrir-conversor"') < pagina.index("</main>")
    assert 'src="conversor.js"' in pagina and 'href="conversor.css"' in pagina


def test_exemplos_com_potencia_de_dez():
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    roteiro = "\nconsole.log(JSON.stringify([1.7e-8, 2e21, -2.5, 3].map((n) => [escreverNumero(n), lerNumero(escreverNumero(n)) === n])));"
    execucao = subprocess.run(
        [node, "--input-type=module", "-"], input=(WEB / "numeros.js").read_text(encoding="utf-8") + roteiro,
        capture_output=True, encoding="utf-8", timeout=30,
    )
    assert json.loads(execucao.stdout) == [["1,7*10^-8", True], ["2*10^21", True], ["-2,5", True], ["3", True]]
