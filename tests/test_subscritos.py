"""Números rebaixados das fórmulas químicas (app/web/quimica.js)."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ARQUIVO = Path(__file__).parent.parent / "app/web/quimica.js"
CASOS = {
    "C3H8 + 5 O2 → 3 CO2 + 4 H2O": "C₃H₈ + 5 O₂ → 3 CO₂ + 4 H₂O",
    "Ca3(PO4)2; (NH4)2CO3; Al2(SO4)3": "Ca₃(PO₄)₂; (NH₄)₂CO₃; Al₂(SO₄)₃",
    "São 2 de NH4⁺ para 1 de SO4²⁻": "São 2 de NH₄⁺ para 1 de SO₄²⁻",
    "Kc = ([NH3]^2) / ([N2]·[H2]^3)": "Kc = ([NH₃]^2) / ([N₂]·[H₂]^3)",
    "CH3-CH2-CH3": "CH₃-CH₂-CH₃",
    "C6H12O6": "C₆H₁₂O₆",
    "CuSO4·5H2O → CuSO4 + 5 H2O": "CuSO₄·5H₂O → CuSO₄ + 5 H₂O",
    "Na2SO4·10H2O": "Na₂SO₄·10H₂O",
    # O que não é fórmula química fica como está.
    "P = 10 atm, 22,4 L e 2^3": "P = 10 atm, 22,4 L e 2^3",
    "1s^2 2s^2 2p^6": "1s^2 2s^2 2p^6",
    "Th-232 e Pb-208": "Th-232 e Pb-208",
    "A3 e x2 e CoX2": "A3 e x2 e CoX2",
    "1,5 mol": "1,5 mol",
    "C = 2·12,011 e 6,02·10^23": "C = 2·12,011 e 6,02·10^23",
}


EQUACOES = {
    "CH4 + 2 O2 -> CO2 + 2H2O": ["CH4", "O2", "CO2", "H2O"],
    "N2 + 3H2 ⇌ 2NH3": ["N2", "H2", "NH3"],
    "N2 + H2 <=> NH3": ["N2", "H2", "NH3"],
    "Ca(OH)2 + 2 HCl → CaCl2 + H2O": ["Ca(OH)2", "HCl", "CaCl2", "H2O"],
    # Enquanto falta um lado, não há substâncias.
    "N2 + H2": [], "N2 + H2 ->": [], "": [], "A -> B -> C": [],
}


def test_subscrever_e_ler_equacoes():
    node = shutil.which("node")
    if not node:
        pytest.skip("node não está instalado")
    roteiro = "\nconsole.log(JSON.stringify((([a, b]) => [a.map(subscrever), b.map(substancias)])(JSON.parse(process.argv.at(-1)))));"
    execucao = subprocess.run([node, "--input-type=module", "-", json.dumps([list(CASOS), list(EQUACOES)])], input=ARQUIVO.read_text(encoding="utf-8") + roteiro,
                              capture_output=True, encoding="utf-8", timeout=30)
    assert execucao.returncode == 0, execucao.stderr
    textos, listas = json.loads(execucao.stdout)
    assert dict(zip(CASOS, textos)) == CASOS
    assert dict(zip(EQUACOES, listas)) == EQUACOES
