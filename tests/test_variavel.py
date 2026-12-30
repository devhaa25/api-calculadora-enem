"""O nome que o aluno dá ao valor procurado, trocado na resposta pelo navegador."""

import json
import re
import shutil
import subprocess
from itertools import combinations
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.fisica.relacoes import RELACOES as FISICA
from app.main import app
from app.matematica.relacoes import RELACOES as MATEMATICA
from app.quimica.relacoes import RELACOES as QUIMICA

cliente = TestClient(app)
WEB = Path(__file__).parent.parent / "app/web"
CATALOGO = json.loads((WEB / "calculos.json").read_text(encoding="utf-8"))
CALCULOS = {f"/{m['id']}/{c['rota']}": c for m in CATALOGO for c in m["calculos"]}
ALVOS = [(rota, f["nome"]) for rota, c in CALCULOS.items() for f in c["campos"] if "simbolo" in f]

# Dados completos dos cálculos que não devolvem todos os valores pelo nome do campo.
COMPLETOS = {
    "/matematica/progressoes": {"tipo": "aritmetica", "a1": 2, "an": 29, "n": 10, "razao": 3},
    "/matematica/lei-dos-cossenos": {"a": 5, "b": 8, "c": 7, "angulo_c": 60},
    "/matematica/lei-dos-senos": {"a": 10, "b": 20, "c": 17.32050807568877, "angulo_a": 30, "angulo_b": 90, "angulo_c": 60},
    "/fisica/muv": {"v0": 20, "v": 10, "a": -10, "t": 1, "d": 15},
    "/fisica/lei-de-ohm": {"tensao": 12, "resistencia": 4, "corrente": 3, "potencia": 36},
    "/quimica/particulas-do-atomo": {"elemento": "Fe", "massa": 56, "neutrons": 30, "carga": 3},
}
EULER = {"figura": "euler", "vertices": 8, "arestas": 12, "faces": 6}
SOMATORIO = {"tipo": "aritmetica", "calcular": "soma", "a1": 2, "an": 29, "n": 10, "soma": 155}
TRIANGULO = {"a": 3, "b": 4, "h": 5, "angulo": 36.86989764584402, "altura": 2.4, "m": 1.8, "n": 3.2}
MOLA = {"sistema": "mola", "massa": 1, "constante": 4, "periodo": 3.14159265}

ROTEIRO = """
const { nomearResposta, renomear } = await import(process.argv.at(-1));
let texto = "";
for await (const parte of process.stdin) texto += parte;
const { respostas, textos } = JSON.parse(texto);
console.log(JSON.stringify({
  respostas: respostas.map(([r, simbolos]) => nomearResposta(r, [{ simbolos, nome: "oi" }])),
  textos: textos.map(([t, trocas]) => renomear(t, trocas)),
}));
"""
TEXTOS = [
    ("m = F / a = 15 / 3", {"m": "oi"}, "oi = F / a = 15 / 3"),
    ("x = 5 m e m = 2 kg", {"m": "oi"}, "x = 5 m e oi = 2 kg"),
    ("k = 5 W/(m·°C)", {"m": "oi"}, "k = 5 W/(m·°C)"),
    ("Isolando v: v² = v₀² + 2·a·ΔS", {"v": "oi"}, "Isolando oi: oi² = v₀² + 2·a·ΔS"),
    ("Soma: até a raiz, a = 2", {"a": "oi"}, "Soma: até a raiz, oi = 2"),
    ("1 / p' = 1 / f - 1 / p", {"p": "oi"}, "1 / p' = 1 / f - 1 / oi"),
    ("U = R·i", {"U": "R1", "i": "U"}, "R1 = R·U"),
]


def resolver_para(rota, alvo):
    """Resolve o cálculo com o alvo em branco e a mesma quantidade de dados do exemplo."""
    calculo = CALCULOS[rota]
    exemplo = calculo["exemplo"]
    campos = [f["nome"] for f in calculo["campos"] if "simbolo" in f]
    completo = COMPLETOS.get(rota)
    if rota == "/fisica/periodo-de-oscilacao" and alvo in MOLA:
        completo = MOLA
    if rota == "/matematica/progressoes" and alvo == "soma":
        completo = SOMATORIO
    if rota == "/matematica/geometria-espacial":
        completo = EULER
    if rota == "/matematica/triangulo-retangulo":
        modo = "metricas" if alvo in ("altura", "m", "n") else "seno" if alvo == "angulo" else "hipotenusa"
        usados = next(set(re.findall(r"{(\w+):", " ".join(linhas))) for m, linhas in calculo["modelo"]["opcoes"].items() if m == modo)
        completo = {"modo": modo, **{k: v for k, v in TRIANGULO.items() if k in usados}}
    if completo is None:
        completo = {**cliente.post(rota, json=exemplo).json()["valores"], **exemplo}
    entradas = {f["nome"] for f in calculo["campos"]}
    fixos = {k: v for k, v in completo.items() if k in entradas and k not in campos}
    outros = [c for c in campos if c != alvo and c in completo]
    quantos = 2 if completo in (MOLA, EULER) else sum(c in exemplo for c in campos)
    for dados in combinations(outros, min(quantos, len(outros))):
        r = cliente.post(rota, json={**fixos, **{c: completo[c] for c in dados}})
        if r.status_code == 200:
            return r.json()
    raise AssertionError(f"{rota}: nenhum caso encontra {alvo}")


@pytest.fixture(scope="module")
def saida(tmp_path_factory):
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    pasta = tmp_path_factory.mktemp("web")
    shutil.copy(WEB / "variavel.js", pasta)
    (pasta / "package.json").write_text('{"type": "module"}')
    (pasta / "roteiro.js").write_text(ROTEIRO, encoding="utf-8")
    simbolos = {(rota, f["nome"]): f["simbolo"] for rota, c in CALCULOS.items() for f in c["campos"] if "simbolo" in f}
    respostas = [(resolver_para(*alvo), [s] if isinstance(s := simbolos[alvo], str) else s) for alvo in ALVOS]
    execucao = subprocess.run(
        [node, str(pasta / "roteiro.js"), (pasta / "variavel.js").as_uri()],
        input=json.dumps({"respostas": respostas, "textos": [t[:2] for t in TEXTOS]}), capture_output=True, encoding="utf-8", timeout=30,
    )
    assert execucao.returncode == 0, execucao.stderr
    return json.loads(execucao.stdout) | {"originais": respostas}


@pytest.mark.parametrize("indice", range(len(ALVOS)), ids=["-".join(a) for a in ALVOS])
def test_resultado_usa_o_nome(saida, indice):
    nova, (original, _) = saida["respostas"][indice], saida["originais"][indice]
    assert "oi = " in nova["resultado"], nova
    assert nova["formula"] == original["formula"]


@pytest.mark.parametrize("indice", range(len(TEXTOS)))
def test_troca_so_o_simbolo(saida, indice):
    assert saida["textos"][indice] == TEXTOS[indice][2]


def test_simbolos_das_relacoes():
    for rel in MATEMATICA + FISICA + QUIMICA:
        campos = {f["nome"]: f.get("simbolo") for f in CALCULOS[f"/{rel.materia}/{rel.rota}"]["campos"]}
        assert campos == {v.nome: v.simbolo if v.padrao is None else None for v in rel.variaveis}, rel.rota
