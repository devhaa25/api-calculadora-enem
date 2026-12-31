import json

import pytest
from fastapi.testclient import TestClient

from app.comum.modelos import ErroCalculo
from app.main import app
from app.quimica.atomo import resolver_distribuicao, resolver_emissoes, resolver_particulas
from app.quimica.composicao import resolver_composicao, resolver_formula_minima, resolver_quantidade
from app.quimica.entalpia import resolver_hess, resolver_ligacoes
from app.quimica.equilibrio_ionico import resolver_kps, resolver_ostwald

cliente = TestClient(app, raise_server_exceptions=False)


def postar(rota, **dados):
    return cliente.post(f"/quimica/{rota}", json=dados)


@pytest.mark.parametrize("dados", [{"massa": 36.03}, {"mol": 2}, {"particulas": 1.204e24}])
def test_quantidade_de_materia(dados):
    v = resolver_quantidade("H2O", **dados).valores
    assert v["mol"] == pytest.approx(2, rel=1e-3)
    assert v["massa"] == pytest.approx(36.03, rel=1e-3)
    assert v["particulas"] == pytest.approx(1.204e24, rel=1e-3)
    assert v["atomos"] == pytest.approx(3.612e24, rel=1e-3)


def test_composicao_percentual():
    r = resolver_composicao("CaCO3", 50)
    assert r.valores["porcentagens"] == pytest.approx({"Ca": 40, "C": 12, "O": 48}, abs=0.06)
    assert r.valores["massas"]["Ca"] == pytest.approx(20, abs=0.05)
    assert sum(r.valores["porcentagens"].values()) == pytest.approx(100)


@pytest.mark.parametrize(
    "elementos, massas, molar, minima, molecular",
    [
        ("C; H; O", [40, 6.7, 53.3], 180, "CH2O", "C6H12O6"),
        ("C, H", [92.3, 7.7], 78, "CH", "C6H6"),
        ("C H", [82.8, 17.2], 58, "C2H5", "C4H10"),
        ("Fe;O", [70, 30], None, "Fe2O3", None),
        ("H; S; O", [2.1, 32.7, 65.2], 98, "H2SO4", "H2SO4"),
        ("P; O", [43.7, 56.3], 284, "P2O5", "P4O10"),
        ("K; Cr; O", [26.6, 35.4, 38], None, "K2Cr2O7", None),
        ("C; H; O", [60, 4.5, 35.5], 180, "C9H8O4", "C9H8O4"),
        ("C; H; O", [42.1, 6.5, 51.4], 342, "C12H22O11", "C12H22O11"),
        ("C; H", [81.8, 18.2], None, "C3H8", None),
    ],
)
def test_formula_minima(elementos, massas, molar, minima, molecular):
    v = resolver_formula_minima(elementos, massas, molar).valores
    assert (v["minima"], v["molecular"]) == (minima, molecular)


@pytest.mark.parametrize(
    "elemento, dados, esperado",
    [
        ("Fe", {"massa": 56, "carga": 3}, (26, 30, 23, 56)),
        ("17", {"neutrons": 18, "carga": -1}, (17, 18, 18, 35)),
        ("H", {"massa": 1}, (1, 0, 1, 1)),
        ("H", {"massa": 1, "carga": 1}, (1, 0, 0, 1)),
        ("Na", {"massa": 23}, (11, 12, 11, 23)),
    ],
)
def test_particulas(elemento, dados, esperado):
    v = resolver_particulas(elemento, **dados).valores
    assert (v["z"], v["neutrons"], v["eletrons"], v["a"]) == esperado


AR = "1s^2 2s^2 2p^6 3s^2 3p^6"
KR = f"{AR} 4s^2 3d^10 4p^6"
XE = f"{KR} 5s^2 4d^10 5p^6"


@pytest.mark.parametrize(
    "elemento, carga, esperado",
    [
        ("H", 1, "sem elétrons"),
        ("H", -1, "1s^2"),
        ("O", -2, "1s^2 2s^2 2p^6"),
        ("Cl", -1, AR),
        ("Ca", 2, AR),
        ("Fe", 0, f"{AR} 4s^2 3d^6"),
        ("Fe", 2, f"{AR} 3d^6"),
        ("Fe", 3, f"{AR} 3d^5"),
        ("Cr", 0, f"{AR} 4s^1 3d^5"),
        ("Cr", 3, f"{AR} 3d^3"),
        ("Cu", 0, f"{AR} 4s^1 3d^10"),
        ("Cu", 1, f"{AR} 3d^10"),
        ("Cu", 2, f"{AR} 3d^9"),
        ("Zn", 2, f"{AR} 3d^10"),
        ("Br", -1, KR),
        ("Mo", 0, f"{KR} 5s^1 4d^5"),
        ("Ag", 1, f"{KR} 4d^10"),
        ("Sn", 2, f"{KR} 5s^2 4d^10"),
        ("Ce", 3, f"{XE} 4f^1"),
        ("Au", 0, f"{XE} 6s^1 4f^14 5d^10"),
        ("Au", 3, f"{XE} 4f^14 5d^8"),
        ("Pb", 2, f"{XE} 6s^2 4f^14 5d^10"),
    ],
)
def test_distribuicao(elemento, carga, esperado):
    r = resolver_distribuicao(elemento, carga)
    assert r.resultado.split(": ")[1] == esperado
    assert sum(r.valores["subniveis"].values()) == r.valores["eletrons"]


@pytest.mark.parametrize(
    "elemento, periodo, grupo",
    [("H", 1, 1), ("He", 1, 18), ("Na", 3, 1), ("Cl", 3, 17), ("Cr", 4, 6), ("Cu", 4, 11), ("Zn", 4, 12), ("Al", 3, 13),
     ("La", 6, None), ("Lu", 6, None), ("Hf", 6, 4), ("Au", 6, 11), ("U", 7, None), ("Og", 7, 18)],
)
def test_posicao_na_tabela(elemento, periodo, grupo):
    v = resolver_distribuicao(elemento).valores
    assert (v["periodo"], v["grupo"]) == (periodo, grupo)


def test_camadas_e_todos_os_elementos():
    assert resolver_distribuicao("Fe").valores["camadas"] == {"K": 2, "L": 8, "M": 14, "N": 2}
    for z in range(1, 119):
        for carga in range(-4, 9):
            try:
                v = resolver_distribuicao(str(z), carga).valores
            except ErroCalculo:
                assert carga < 0 or carga > z
            else:
                assert sum(v["subniveis"].values()) == z - carga


def test_emissoes():
    v = resolver_emissoes("Th", 232, elemento_final="Pb", massa_final=208).valores
    assert (v["alfas"], v["betas"]) == (6, 4)
    v = resolver_emissoes("U", 238, elemento_final="82", massa_final=206).valores
    assert (v["alfas"], v["betas"]) == (8, 6)
    assert resolver_emissoes("Th", 232, elemento_final="Ra", massa_final=228).resultado == "1 emissão alfa (α); 0 emissões beta (β)"
    assert resolver_emissoes("U", 238, alfas=1).resultado == "Núcleo final: Th-234; Z = 90; A = 234"
    assert resolver_emissoes("C", 14, betas=1).resultado == "Núcleo final: N-14; Z = 7; A = 14"


def test_titulacao():
    # 25 mL de H2SO4 gastam 50 mL de NaOH 0,1 mol/L.
    assert postar("titulacao", va=25, x=2, cb=0.1, vb=50).json()["valores"]["ca"] == pytest.approx(0.1)
    # 20 mL de HCl 0,1 mol/L e NaOH 0,2 mol/L.
    assert postar("titulacao", ca=0.1, va=20, cb=0.2).json()["valores"]["vb"] == pytest.approx(10)
    assert postar("titulacao", ca=0.1, va=20).status_code == 422


@pytest.mark.parametrize(
    "x, y, s, kps",
    [(1, 1, 1e-5, 1e-10), (1, 2, 1e-3, 4e-9), (2, 1, 1e-4, 4e-12), (1, 3, 1e-3, 2.7e-11), (3, 2, 1e-6, 1.08e-28)],
)
def test_kps(x, y, s, kps):
    assert resolver_kps(x, y, solubilidade=s).valores["kps"] == pytest.approx(kps)
    assert resolver_kps(x, y, kps=kps).valores["solubilidade"] == pytest.approx(s)


def test_ostwald():
    k = resolver_ostwald(alfa=2, molaridade=0.05).valores["constante"]
    assert k == pytest.approx(2.04e-5, rel=1e-3)  # 2·10^-5 com a aproximação
    assert resolver_ostwald(constante=k, molaridade=0.05).valores["alfa"] == pytest.approx(2)
    assert resolver_ostwald(constante=k, alfa=2).valores["molaridade"] == pytest.approx(0.05)
    v = resolver_ostwald(constante=1.8e-5, molaridade=0.1).valores
    assert v["alfa"] == pytest.approx(1.33, abs=0.01)
    assert v["ions"] == pytest.approx(1.33e-3, abs=1e-5)
    assert resolver_ostwald(constante=1e12, molaridade=1e-12).valores["alfa"] <= 100


def test_entalpias():
    assert resolver_ligacoes([1, 1], [436, 243], [2], [432]).valores["delta_h"] == -185
    # CH4 + 2 O2 -> CO2 + 2 H2O
    assert resolver_ligacoes([4, 2], [413, 495], [2, 4], [799, 463]).valores["delta_h"] == -808
    # C + 2 H2 -> CH4 a partir das combustões
    assert resolver_hess([-394, -286, -891], [1, 2, -1]).valores["delta_h"] == -75


@pytest.mark.parametrize(
    "calcular",
    [
        lambda: resolver_quantidade("H2O"),
        lambda: resolver_quantidade("H2O", massa=1, mol=1),
        lambda: resolver_quantidade("H2O", massa=0),
        lambda: resolver_quantidade("Xx", massa=1),
        lambda: resolver_composicao("CaCO3", -1),
        lambda: resolver_formula_minima("C; Xx", [1, 2]),
        lambda: resolver_formula_minima("C", [1]),
        lambda: resolver_formula_minima("C; C", [1, 2]),
        lambda: resolver_formula_minima("C; H", [1, 2, 3]),
        lambda: resolver_formula_minima("C; H", [1, 0]),
        lambda: resolver_formula_minima("C; H", [1e-12, 1e12]),
        lambda: resolver_formula_minima("C; H; O", [40, 6.7, 53.3], 100),
        lambda: resolver_particulas("Fe"),
        lambda: resolver_particulas("Fe", massa=56, neutrons=30),
        lambda: resolver_particulas("Fe", massa=20),
        lambda: resolver_particulas("119", massa=300),
        lambda: resolver_particulas("0", massa=300),
        lambda: resolver_particulas("H", massa=1, carga=2),
        lambda: resolver_distribuicao("fe"),
        lambda: resolver_distribuicao("Cl", -2),
        lambda: resolver_distribuicao("Ne", -1),
        lambda: resolver_emissoes("U", 238),
        lambda: resolver_emissoes("U", 238, alfas=0, betas=0),
        lambda: resolver_emissoes("U", 238, alfas=50),
        lambda: resolver_emissoes("U", 238, elemento_final="Pb"),
        lambda: resolver_emissoes("U", 238, alfas=1, massa_final=234),
        lambda: resolver_emissoes("U", 238, elemento_final="Pb", massa_final=207),
        lambda: resolver_emissoes("U", 238, elemento_final="U", massa_final=238),
        lambda: resolver_emissoes("U", 238, elemento_final="H", massa_final=234),
        lambda: resolver_kps(1, 1),
        lambda: resolver_kps(1, 1, 1e-5, 1e-10),
        lambda: resolver_kps(1, 1, solubilidade=0),
        lambda: resolver_ostwald(alfa=100, molaridade=1),
        lambda: resolver_ostwald(alfa=1),
        lambda: resolver_ligacoes([1], [436, 243], [2], [432]),
        lambda: resolver_ligacoes([1], [-436], [2], [432]),
        lambda: resolver_hess([1, 2], [1]),
        lambda: resolver_hess([1], [0]),
    ],
)
def test_erros(calcular):
    with pytest.raises(ErroCalculo):
        calcular()


EXTREMOS = [1e12, -1, 1e-60, 0]
ROTAS = [
    "quantidade-de-materia", "massa-molar", "formula-minima", "particulas-do-atomo", "titulacao", "produto-de-solubilidade",
    "constante-de-ionizacao", "energia-de-ligacao", "lei-de-hess", "emissoes-radioativas",
]


@pytest.mark.parametrize("rota", ROTAS)
def test_extremos_nao_geram_erro_500(rota):
    """Troca cada número do exemplo, um ou dois por vez, por valores extremos."""
    catalogo = json.loads(cliente.get("/calculos.json").text)
    calculo = next(c for m in catalogo if m["id"] == "quimica" for c in m["calculos"] if c["rota"] == rota)
    numericos = [c for c in calculo["campos"] if c["tipo"] in ("numero", "lista")]

    def valor(campo, x):
        return [x] * len(calculo["exemplo"][campo["nome"]]) if campo["tipo"] == "lista" else x

    for a in numericos:
        for b in numericos:
            for x in EXTREMOS:
                for y in EXTREMOS:
                    dados = {**calculo["exemplo"], a["nome"]: valor(a, x), b["nome"]: valor(b, y)}
                    r = postar(rota, **dados)
                    assert r.status_code in (200, 422), (dados, r.text)
                    assert "erro" in r.json() or r.json()["resultado"]
