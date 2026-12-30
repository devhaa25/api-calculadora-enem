"""Calculadora de quatro operações da tela inicial, que roda só no navegador."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)
ANALISADOR = Path(__file__).parent.parent / "app/web/expressao.js"

# Cada caso é a sequência de teclas (< apaga, C limpa) e o que o visor mostra: conta e resultado ou erro.
CASOS = [
    ("2+3×4=", "2+3×4 =", "14"),
    ("(2+3)×4=", "(2+3)×4 =", "20"),
    ("10−4−3=", "10−4−3 =", "3"),
    ("16÷4÷2=", "16÷4÷2 =", "2"),
    ("−5+2=", "−5+2 =", "−3"),
    ("2×−3=", "2×−3 =", "−6"),
    ("−(2+3)=", "−(2+3) =", "−5"),
    ("0,1+0,2=", "0,1+0,2 =", "0,3"),
    ("0,1+0,2−0,3=", "0,1+0,2−0,3 =", "0"),
    (",5+1=", "0,5+1 =", "1,5"),
    ("50%=", "50% =", "0,5"),
    ("200×10%=", "200×10% =", "20"),
    ("200+10%=", "200+10% =", "200,1"),
    ("1÷3=", "1÷3 =", "0,333333333333"),
    ("2÷3=", "2÷3 =", "0,666666666667"),
    ("1÷8=", "1÷8 =", "0,125"),
    ("1−0,0000000000001=", "1−0,0000000000001 =", "1"),
    ("999999×999999=", "999999×999999 =", "999998000001"),
    ("1000000×1000000=", "1000000×1000000 =", "1×10¹²"),
    ("1÷80000000=", "1÷80000000 =", "1,25×10⁻⁸"),
    # Continuação e recomeço depois do "="
    ("2+3=×4=", "5×4 =", "20"),
    ("2−5=−1=", "−3−1 =", "−4"),
    ("1÷3=×3=", "0,333333333333×3 =", "1"),
    ("2+3=7", "7", ""),
    ("2+3=,5", "0,5", ""),
    ("2+3=(", "(", ""),
    ("2+3==", "2+3 =", "5"),
    ("2+3=<", "2+3", ""),
    ("2+3=+<4", "4", ""),
    # Digitação
    ("", "", "0"),
    ("12<", "1", ""),
    ("12<<<", "", "0"),
    ("12+3C", "", "0"),
    ("1,2,3", "1,23", ""),
    ("007", "7", ""),
    ("2+×3=", "2×3 =", "6"),
    ("2×−+3=", "2+3 =", "5"),
    ("×2", "2", ""),
    ("(×2", "(2", ""),
    ("6÷2(1+2)=", "6÷2×(1+2) =", "9"),
    ("(2)3=", "(2)×3 =", "6"),
    # Erros mantêm a conta na tela para correção
    ("5÷0=", "5÷0", "Não é possível dividir por zero."),
    ("5÷(2−2)=", "5÷(2−2)", "Não é possível dividir por zero."),
    ("5÷0=<2=", "5÷2 =", "2,5"),
    ("2+=", "2+", "A conta está incompleta: falta um número no final."),
    ("()=", "()", "A conta está incompleta: falta um número antes de “)”."),
    ("(2+3=", "(2+3", "Falta fechar um parêntese."),
    ("2)=", "2)", "Há um parêntese fechado sem ter sido aberto."),
    ("9" * 100 + "=×" + "9" * 9 + "=", None, "O resultado é grande demais para esta calculadora."),
    ("9" * 101, "9" * 100, "A conta pode ter no máximo 100 caracteres."),
]

ROTEIRO = """
const casos = JSON.parse(process.argv.at(-1));
const especiais = { "<": "apagar", C: "limpar" };
console.log(JSON.stringify(casos.map((teclas) => {
  const { conta, resultado, erro } = mostrar([...teclas].reduce((e, t) => pressionar(e, especiais[t] ?? t), INICIO));
  return [conta, erro || resultado];
})));
"""


@pytest.mark.parametrize("arquivo", ["simples.js", "expressao.js", "simples.css", "calculadora.png"])
def test_arquivos_servidos(arquivo):
    assert cliente.get(f"/{arquivo}").status_code == 200


def test_tela_inicial_tem_a_calculadora():
    pagina = cliente.get("/").text
    inicio = pagina[pagina.index('<main id="inicio"'):pagina.index("</main>")]
    assert inicio.index('id="areas"') < inicio.index('id="simples-teclas"')
    assert 'src="simples.js"' in pagina and 'href="simples.css"' in pagina


@pytest.fixture(scope="module")
def visores():
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    # O código vai pela entrada padrão para ser lido como módulo em qualquer versão do node.
    execucao = subprocess.run(
        [node, "--input-type=module", "-", json.dumps([teclas for teclas, _, _ in CASOS])],
        input=ANALISADOR.read_text(encoding="utf-8") + ROTEIRO,
        capture_output=True, encoding="utf-8", timeout=30,
    )
    assert execucao.returncode == 0, execucao.stderr
    return json.loads(execucao.stdout)


@pytest.mark.parametrize("indice", range(len(CASOS)), ids=[c[0][:20] or "vazio" for c in CASOS])
def test_visor(visores, indice):
    _, conta, resultado = CASOS[indice]
    if conta is not None:
        assert visores[indice][0] == conta
    assert visores[indice][1] == resultado
