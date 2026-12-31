"""Modo científico da calculadora da tela inicial, que roda só no navegador."""

import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)
WEB = Path(__file__).parent.parent / "app/web"
RAD = "rad"

# Teclas separadas por espaço (< apaga, C limpa), o que o visor mostra e, se for o caso, a unidade do ângulo.
CASOS = [
    # Potências: exatas sempre que o expoente é inteiro
    ("5 ² =", "5² =", "25"),
    ("− 3 ² =", "−3² =", "−9"),
    ("( − 3 ) ² =", "(−3)² =", "9"),
    ("2 ^ 3 ^ 2 =", "2^3^2 =", "512"),
    ("2 × 3 ² =", "2×3² =", "18"),
    ("2 ^ 10 =", "2^10 =", "1024"),
    ("2 ^ − 1 =", "2^−1 =", "0,5"),
    ("10ˣ − 3 =", "10^−3 =", "0,001"),
    ("5 10ˣ 3 =", "5×10^3 =", "5000"),
    ("0,1 ² =", "0,1² =", "0,01"),
    ("4 ^ 0,5 =", "4^0,5 =", "2"),
    ("8 ^ ( 2 ÷ 3 ) =", "8^(2÷3) =", "4"),
    ("8 ^ ( − 1 ÷ 3 ) =", "8^(−1÷3) =", "0,5"),
    ("2 ^ 0,5 =", "2^0,5 =", "1,41421356237"),
    ("2 ^ 50 % =", "2^50% =", "1,41421356237"),
    ("1,0001 ^ 100000 =", "1,0001^100000 =", "22015,4560486"),
    ("2 ^ 1000 ÷ 2 ^ 998 =", "2^1000÷2^998 =", "4"),
    ("5 ^ 0 =", "5^0 =", "1"),
    ("0 ^ 3 =", "0^3 =", "0"),
    ("4 ⁻¹ =", "4⁻¹ =", "0,25"),
    ("3 ⁻¹ × 3 =", "3⁻¹×3 =", "1"),
    ("2 × + ^ 3 =", "2^3 =", "8"),
    ("2 ^ × 3 =", "2×3 =", "6"),
    ("2 ^ − + 1 =", "2+1 =", "3"),
    # Raízes
    ("√ 9 =", "√(9) =", "3"),
    ("2 √ 9 =", "2×√(9) =", "6"),
    ("√ 2 ) ² =", "√(2)² =", "2"),
    ("√ 2 ² =", "√(2²) =", "2"),
    ("√ 2 ) × √ 2 ) − 2 =", "√(2)×√(2)−2 =", "0"),
    ("√ 2 ) − √ 2 =", "√(2)−√(2) =", "0"),
    ("√ 0,25 =", "√(0,25) =", "0,5"),
    ("√ 2 =", "√(2) =", "1,41421356237"),
    ("3 ⁿ√ 8 =", "³√(8) =", "2"),
    ("3 ⁿ√ − 27 =", "³√(−27) =", "−3"),
    ("5 × 4 ⁿ√ 16 =", "5×⁴√(16) =", "10"),
    ("10 ⁿ√ 1024 =", "¹⁰√(1024) =", "2"),
    ("5 ² 3 ⁿ√ 8 =", "5²×³√(8) =", "50"),
    # Porcentagem e fatorial
    ("50 % + 1 =", "50%+1 =", "1,5"),
    ("5 ! =", "5! =", "120"),
    ("0 ! =", "0! =", "1"),
    ("2 ^ 3 ! =", "2^3! =", "64"),
    ("3 ! ² =", "3!² =", "36"),
    ("− 3 ! =", "−3! =", "−6"),
    ("100 ! ÷ 98 ! =", "100!÷98! =", "9900"),
    ("20 ! =", "20! =", "2,43290200818×10¹⁸"),
    ("√ 9 ) ! =", "√(9)! =", "6"),
    # Trigonometria em graus
    ("sen 30 =", "sen(30) =", "0,5"),
    ("sen 30 ) + 1 =", "sen(30)+1 =", "1,5"),
    ("sen 30 ) ² =", "sen(30)² =", "0,25"),
    ("cos 60 =", "cos(60) =", "0,5"),
    ("sen 180 =", "sen(180) =", "0"),
    ("sen − 30 =", "sen(−30) =", "−0,5"),
    ("sen 390 =", "sen(390) =", "0,5"),
    ("sen 10 ^ 20 =", "sen(10^20) =", "−0,984807753012"),
    ("cos 90 =", "cos(90) =", "0"),
    ("cos 180 =", "cos(180) =", "−1"),
    ("tg 45 =", "tg(45) =", "1"),
    ("tg 135 =", "tg(135) =", "−1"),
    ("tg 60 =", "tg(60) =", "1,73205080757"),
    ("tg 60 ) ² =", "tg(60)² =", "3"),
    ("sen 40 ) ² + cos 40 ) ² − 1 =", "sen(40)²+cos(40)²−1 =", "0"),
    ("arcsen 0,5 =", "arcsen(0,5) =", "30"),
    ("arccos − 1 =", "arccos(−1) =", "180"),
    ("arccos 0,5 =", "arccos(0,5) =", "60"),
    ("arctg 1 =", "arctg(1) =", "45"),
    ("arcsen √ 3 ) ÷ 2 =", "arcsen(√(3)÷2) =", "60"),
    ("sen arcsen 0,3 =", "sen(arcsen(0,3)) =", "0,3"),
    # Trigonometria em radianos
    ("sen π ÷ 6 =", "sen(π÷6) =", "0,5", RAD),
    ("sen π =", "sen(π) =", "0", RAD),
    ("sen 2 π =", "sen(2×π) =", "0", RAD),
    ("sen 1000000 π =", "sen(1000000×π) =", "0", RAD),
    ("cos π ÷ 2 =", "cos(π÷2) =", "0", RAD),
    ("tg π ÷ 4 =", "tg(π÷4) =", "1", RAD),
    ("sen 30 =", "sen(30) =", "−0,988031624093", RAD),
    ("arcsen 1 =", "arcsen(1) =", "1,57079632679", RAD),
    ("arctg 1 ) × 4 − π =", "arctg(1)×4−π =", "0", RAD),
    # Logaritmos, π, e
    ("log 1000 =", "log(1000) =", "3"),
    ("log 0,001 =", "log(0,001) =", "−3"),
    ("log 1 =", "log(1) =", "0"),
    ("log 2 =", "log(2) =", "0,301029995664"),
    ("log 2 ) + log 5 =", "log(2)+log(5) =", "1"),
    ("log 2 ^ 2000 =", "log(2^2000) =", "602,059991328"),
    ("ln e =", "ln(e) =", "1"),
    ("ln eˣ 3 =", "ln(e^3) =", "3"),
    ("ln 8 ) ÷ ln 2 =", "ln(8)÷ln(2) =", "3"),
    ("ln 1,0000000001 =", "ln(1,0000000001) =", "9,9999999995×10⁻¹¹"),
    ("eˣ 2 =", "e^2 =", "7,38905609893"),
    ("eˣ 100 =", "e^100 =", "2,68811714182×10⁴³"),
    ("π =", "π =", "3,14159265359"),
    ("2 π =", "2×π =", "6,28318530718"),
    ("π 2 =", "π×2 =", "6,28318530718"),
    ("e =", "e =", "2,71828182846"),
    # Módulo
    ("| 2 − 5 | =", "|2−5| =", "3"),
    ("2 | − 3 | + 1 =", "2×|−3|+1 =", "7"),
    ("| | − 2 | − 5 | =", "||−2|−5| =", "3"),
    ("| − 3 | | 2 | =", "|−3|×|2| =", "6"),
    # Resultado anterior
    ("2 + 3 = Ans ² + Ans =", "Ans²+Ans =", "30"),
    ("1 ÷ 3 = 1 + 1 = C Ans ) =", "Ans)", "Há um parêntese fechado sem ter sido aberto."),
    ("1 ÷ 3 = C 3 Ans =", "3×Ans =", "1"),
    ("2 + 3 = Ans + 1 = < =", "Ans+1 =", "6"),
    ("2 + 3 = ² =", "5² =", "25"),
    ("2 − 5 = ² =", "(−3)² =", "9"),
    ("10 ^ 12 = ² =", "(1×10¹²)² =", "1×10²⁴"),
    ("2 + 3 = √ 4 =", "√(4) =", "2"),
    # Apagar tira a tecla inteira
    ("2 + sen <", "2+", ""),
    ("2 + arcsen 3 < <", "2+", ""),
    ("4 ⁻¹ <", "4", ""),
    ("3 ⁿ√ <", "", "0"),
    ("5 = Ans <", "", "0"),
    # Erros
    ("sen", "sen(", ""),
    ("√ − 4 =", "√(−4", "A raiz quadrada de um número negativo não existe nos números reais."),
    ("4 ⁿ√ − 16 =", "⁴√(−16", "A raiz de índice 4 de um número negativo não existe nos números reais."),
    ("log 0 =", "log(0", "O logaritmo só existe para números maiores que zero."),
    ("ln − 2 =", "ln(−2", "O logaritmo só existe para números maiores que zero."),
    ("0 ^ 0 =", "0^0", "0⁰ é uma indeterminação: todo x⁰ dá 1, mas todo 0ˣ dá 0, e não há como escolher um valor."),
    ("0 ^ − 1 =", "0^−1", "Zero não pode ter expoente negativo, porque isso seria dividir por zero."),
    ("0 ⁻¹ =", "0⁻¹", "Não é possível dividir por zero."),
    ("( − 8 ) ^ 0,5 =", "(−8)^0,5",
     "Um número negativo só pode ter expoente inteiro. Para uma raiz, use a tecla ⁿ√."),
    ("2,5 ! =", "2,5!", "O fatorial só existe para números naturais: 0, 1, 2, 3…"),
    ("( − 3 ) ! =", "(−3)!", "O fatorial só existe para números naturais: 0, 1, 2, 3…"),
    ("100 ! =", "100!", "O resultado é grande demais para esta calculadora."),
    ("1001 ! =", "1001!", "Esta calculadora faz fatoriais só até 1000!."),
    ("9 ^ 9 ^ 9 =", "9^9^9", "O resultado é grande demais para esta calculadora."),
    ("9 ^ − 9 ^ 9 =", "9^−9^9", "O resultado é pequeno demais para esta calculadora."),
    ("9 ^ 9 ^ 9 ^ 9 =", "9^9^9^9", "O resultado é grande demais para esta calculadora."),
    ("tg 90 =", "tg(90",
     "A tangente não existe em 90°, em 270° e nos ângulos equivalentes, porque neles o cosseno é zero."),
    ("arcsen 2 =", "arcsen(2",
     "O arcsen só existe para números de −1 a 1, porque o seno nunca sai desse intervalo."),
    ("sen =", "sen(", "A conta está incompleta: falta um número no final."),
    ("( sen 30 =", "(sen(30", "Falta fechar um parêntese."),
    ("| 3 =", "|3", "Falta fechar o módulo com outra barra: |x|."),
    ("Ans =", "Ans", "Ainda não há um resultado anterior para a tecla Ans."),
    ("²", "", "Digite primeiro o número e depois esta tecla."),
    ("ⁿ√", "", "Digite antes o índice da raiz, de 2 a 999. Para a raiz quarta de 16: 4, ⁿ√, 16."),
    ("2 ² ²", "2²", "Para elevar uma potência a outro expoente, use parênteses: (2²)^3."),
    ("3 ! !", "3!", "Para o fatorial de um fatorial, use parênteses: (3!)!."),
    # O erro some e a conta continua
    ("2 ² ² + 1 =", "2²+1 =", "5"),
]

# Sem parênteses, a função vale só para o número seguinte.
SEM_PARENTESES = [("sen30+1", "1,5"), ("√9+16", "19"), ("2×√9", "6"), ("log100×3", "6"), ("−√4", "−2")]

ESPECIAIS = {"<": "apagar", "C": "limpar"}


def separar(teclas):
    for tecla in teclas.split():
        yield from tecla if re.fullmatch(r"[\d,]+", tecla) else [ESPECIAIS.get(tecla, tecla)]


@pytest.fixture(scope="module")
def executar(tmp_path_factory):
    """Roda um roteiro com o expressao.js já importado e devolve o JSON que ele escreve."""
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    pasta = tmp_path_factory.mktemp("web")
    shutil.copy(WEB / "expressao.js", pasta)
    (pasta / "package.json").write_text('{"type": "module"}')
    base = """
import * as c from "./expressao.js";
import { readFileSync } from "node:fs";
const resolver = (t, o) => { try { return c.escrever(c.avaliar(t, null, o)); } catch (e) { return e.message; } };
const roteiro = (dados) => { CORPO };
console.log(JSON.stringify(roteiro(JSON.parse(readFileSync(0, "utf-8")))));
"""

    def rodar(corpo, dados):
        (pasta / "roteiro.js").write_text(base.replace("CORPO", corpo), encoding="utf-8")
        execucao = subprocess.run(
            [node, str(pasta / "roteiro.js")], input=json.dumps(dados),
            capture_output=True, encoding="utf-8", timeout=30,
        )
        assert execucao.returncode == 0, execucao.stderr
        return json.loads(execucao.stdout)

    return rodar


@pytest.fixture(scope="module")
def visores(executar):
    corpo = """return dados.map(([teclas, graus]) => {
      const { conta, resultado, erro } = c.mostrar(teclas.reduce((e, t) => c.pressionar(e, t, { graus }), c.INICIO));
      return [conta, erro || resultado];
    });"""
    return executar(corpo, [[list(separar(c[0])), RAD not in c[3:]] for c in CASOS])


@pytest.mark.parametrize("indice", range(len(CASOS)), ids=[" ".join(c[0:1] + c[3:]) for c in CASOS])
def test_visor(visores, indice):
    assert visores[indice] == list(CASOS[indice][1:3])


def test_sem_parenteses(executar):
    obtidos = executar("return dados.map((t) => resolver(t));", [t for t, _ in SEM_PARENTESES])
    assert obtidos == [r for _, r in SEM_PARENTESES]


def test_comparacao_com_o_python(executar):
    """Seno, cosseno, arcos, logaritmos, raízes e potências batem com o módulo math em 11 algarismos."""
    contas = []
    for i in range(-40, 41):
        x = i * 0.37 + 0.011
        texto = f"{x:.3f}".replace(".", ",").replace("-", "−")
        x = round(x, 3)
        graus = x * 29
        contas += [(f"sen({texto})", math.sin(x), False), (f"cos({texto})", math.cos(x), False)]
        contas += [(f"tg({texto})", math.tan(x), False), (f"arctg({texto})", math.degrees(math.atan(x)), True)]
        contas += [(f"sen({texto}×29)", math.sin(math.radians(graus)), True), (f"e^({texto})", math.exp(x), True)]
        if x > 0:
            contas += [(f"log({texto})", math.log10(x), True), (f"ln({texto})", math.log(x), True)]
            contas += [(f"√({texto})", math.sqrt(x), True), (f"⁷√({texto})", x ** (1 / 7), True)]
            contas += [(f"{texto}^2,7", x**2.7, True)]
        if abs(x) < 1:
            contas += [(f"arcsen({texto})", math.asin(x), False), (f"arccos({texto})", math.acos(x), False)]
    obtidos = executar("return dados.map(([t, graus]) => resolver(t, { graus }));", [[t, g] for t, _, g in contas])
    for (texto, esperado, _), obtido in zip(contas, obtidos):
        numero, _, expoente = obtido.partition("×10")
        expoente = expoente.translate(str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")) or "0"
        valor = float(numero.replace("−", "-").replace(",", ".") + "e" + expoente)
        assert valor == pytest.approx(esperado, rel=2e-11, abs=1e-14), texto


def test_contas_enormes_nao_travam(executar):
    contas = [
        "×".join(["1000!"] * 16), "×".join(["9^3000"] * 14), "÷".join(["1,0001^99999"] * 7),
        "(" * 20 + "9" + "^9)" * 20, "9999999^0,999999999", "1,0000001^99999999999", "999√(9^3000)",
        "9" * 100 + "!", "sen(" + "9" * 90 + ")",
    ]
    tempo, respostas = executar(
        "const t = performance.now(); const r = dados.map((d) => resolver(d)); return [performance.now() - t, r];", contas)
    assert tempo < 3000
    assert all(isinstance(r, str) and r for r in respostas)


def test_janela_tem_os_dois_modos():
    pagina = cliente.get("/").text
    janela = pagina[pagina.index('<dialog id="simples"'):pagina.index('<dialog id="conversor"')]
    for texto in ("Padrão", "Científica", "Graus", "Radianos", 'id="simples-atalhos"', 'id="simples-funcoes"'):
        assert texto in janela
    # Toda tecla de função tem nome falado, porque o símbolo sozinho não é lido.
    funcoes = janela[janela.index('id="simples-funcoes"'):]
    funcoes = re.findall(r"<button[^>]*>", funcoes[:funcoes.index("</div>")])
    assert len(funcoes) == 20
    assert all("aria-label=" in botao and "data-tecla=" in botao for botao in funcoes)


def test_teclas_da_tela_sao_conhecidas(executar):
    """Depois do número 4, toda tecla de função muda a conta, sem erro."""
    pagina = cliente.get("/").text
    funcoes = pagina[pagina.index('id="simples-funcoes"'):]
    teclas = re.findall(r'data-tecla="([^"]+)"', funcoes[:funcoes.index("</div>")])
    corpo = "return dados.map((t) => c.pressionar(c.pressionar(c.INICIO, '4'), t)).map((e) => [e.texto, e.erro]);"
    for tecla, (texto, erro) in zip(teclas, executar(corpo, teclas)):
        assert erro == "" and texto != "4", tecla
