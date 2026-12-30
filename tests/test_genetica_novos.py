import pytest
from fastapi.testclient import TestClient

from app.comum.modelos import ErroCalculo
from app.genetica.descendencia import resolver_descendencia, resolver_gametas
from app.genetica.herancas import resolver_alelos_multiplos, resolver_efeito, resolver_quantitativa, resolver_sexo
from app.genetica.molecular import CODIGO, resolver_chargaff, resolver_sintese
from app.main import app


def test_gametas_de_um_individuo():
    v = resolver_gametas("AaBBCcDd").valores
    assert v["tipos_de_gametas"] == [8]
    assert len(v["gametas"][0]) == 8 and "ABCD" in v["gametas"][0]
    assert resolver_gametas("AABBcc").valores == {"tipos_de_gametas": [1], "gametas": [["ABc"]]}


def test_combinacoes_do_triibrido():
    v = resolver_gametas("AaBbCc", "AaBbCc").valores
    assert (v["combinacoes"], v["genotipos"], v["fenotipos"]) == (64, 27, 8)
    v = resolver_gametas("AaBb", "bbaa").valores  # cruzamento-teste
    assert (v["combinacoes"], v["genotipos"], v["fenotipos"]) == (4, 4, 4)


def test_muitos_genes_nao_lista_gametas():
    assert resolver_gametas("AaBbCcDdEeFfGgHhIiJj").valores == {"tipos_de_gametas": [1024], "gametas": [[]]}


@pytest.mark.parametrize(
    "dados, fracao",
    [
        ((1 / 4, 3, 1), "27/64"),  # um albino em três filhos de Aa × Aa
        ((1 / 4, 3, 1, "ordem_definida"), "9/64"),  # só o primeiro albino
        ((1 / 4, 2, 1, "ao_menos"), "7/16"),
        ((1 / 4, 1, 1, "qualquer_ordem", "menina"), "1/8"),  # uma menina albina
        ((1 / 2, 4, 2), "3/8"),
        ((1 / 3, 2, 2), "1/9"),  # 0,333... volta a ser 1/3
        ((0, 5, 0), "1"),
        ((1, 5, 4), "0"),
        ((0.5, 3, 0, "ao_menos"), "1"),
    ],
)
def test_descendencia(dados, fracao):
    assert resolver_descendencia(*dados).valores["fracao"] == fracao


def test_quantitativa():
    # Abóboras: aabb com 1500 g e AABB com 2500 g; cada alelo dominante soma 250 g.
    v = resolver_efeito(1500, 2500, genes=2, alelos=2).valores
    assert (v["efeito"], v["fenotipos"], v["valor"]) == (250, 5, 2000)
    assert [c["proporcao"] for c in v["classes"]] == ["1/16", "1/4", "3/8", "1/4", "1/16"]
    assert resolver_efeito(0, 60, fenotipos=7).valores["genes"] == 3
    assert resolver_quantitativa("efeito", 1500, 2500, genes=2, alelos=2).valores == v
    prole = resolver_quantitativa("cruzamento", genotipo1="AaBb", genotipo2="AaBb")
    assert "(proporção 1 : 4 : 6 : 4 : 1)" in prole.resultado


@pytest.mark.parametrize(
    "g1, g2, fenotipos",
    [
        ("C/ch", "cch/c", {"selvagem (aguti)": "1/2", "chinchila": "1/4", "himalaia": "1/4"}),
        ("C/c", "C/c", {"selvagem (aguti)": "3/4", "albino": "1/4"}),
        ("cch/ch", "ch/c", {"chinchila": "1/2", "himalaia": "1/2"}),
        ("c/c", "c/c", {"albino": "1"}),
    ],
)
def test_coelhos(g1, g2, fenotipos):
    assert resolver_alelos_multiplos(g1, g2).valores["fenotipos"] == fenotipos


@pytest.mark.parametrize(
    "mae, pai, esperado",
    [("Cc", "Cc", ("1/4", "3/4", "1/2")), ("cc", "CC", ("0", "1", "1/2")), ("cc", "Cc", ("0", "1/2", "1/4"))],
)
def test_calvicie(mae, pai, esperado):
    v = resolver_sexo("influenciada", mae, pai).valores
    assert (v["afetadas_entre_filhas"], v["afetados_entre_filhos"], v["afetados_total"]) == esperado


def test_restrita_ao_y():
    v = resolver_sexo("restrita_y").valores
    assert (v["afetadas_entre_filhas"], v["afetados_entre_filhos"], v["afetados_total"]) == ("0", "1", "1/2")
    assert resolver_sexo("restrita_y", pai_afetado="nao").valores["afetados_total"] == "0"


def test_codigo_genetico():
    assert len(CODIGO) == 64
    assert {c for c, a in CODIGO.items() if a == "*"} == {"UAA", "UAG", "UGA"}
    assert [c for c, a in CODIGO.items() if a == "M"] == ["AUG"]
    assert [c for c, a in CODIGO.items() if a == "W"] == ["UGG"]
    esperado = {"UUU": "F", "CUG": "L", "AUA": "I", "GUG": "V", "UCU": "S", "AGU": "S", "CCG": "P", "ACA": "T", "GCU": "A",
                "UAC": "Y", "CAU": "H", "CAA": "Q", "AAU": "N", "AAA": "K", "GAC": "D", "GAG": "E", "UGC": "C", "CGA": "R", "AGG": "R", "GGG": "G"}
    assert {c: CODIGO[c] for c in esperado} == esperado


@pytest.mark.parametrize("sequencia, fita", [("TAC AAA CCG ATT", "molde"), ("atg-ttt-ggc-taa", "codificante"), ("AUGUUUGGCUAA", "rnam")])
def test_sintese(sequencia, fita):
    v = resolver_sintese(sequencia, fita).valores
    assert v == {"rnam": "AUGUUUGGCUAA", "codons": ["AUG", "UUU", "GGC"], "aminoacidos": ["Met", "Fen", "Gli"], "codon_de_parada": "UAA"}


def test_leitura_a_partir_do_aug_e_sobra():
    r = resolver_sintese("GGAUGGUGCA", "rnam", "aug")
    assert r.valores["aminoacidos"] == ["Met", "Val"] and r.valores["codon_de_parada"] is None
    assert "Sobra(m) 2 base(s)" in r.passos[-1]
    assert resolver_sintese("UAAGGG", "rnam").valores["aminoacidos"] == []


def test_chargaff():
    v = resolver_chargaff("C", 20, 1000).valores
    assert v["porcentagens"] == {"A": 30, "T": 30, "C": 20, "G": 20}
    assert v["quantidades"] == {"A": 300, "T": 300, "C": 200, "G": 200}
    assert v["ligacoes_de_hidrogenio"] == 1200
    assert resolver_chargaff("T", 18).valores["porcentagens"] == {"A": 18, "T": 18, "C": 32, "G": 32}


@pytest.mark.parametrize(
    "calcular",
    [
        lambda: resolver_gametas("Ab"),
        lambda: resolver_gametas("Aa", "Bb"),
        lambda: resolver_descendencia(25, 3, 1),
        lambda: resolver_descendencia(0.25, 2, 3),
        lambda: resolver_descendencia(0.25, 21, 1),
        lambda: resolver_descendencia(1e-60, 20, 20),
        lambda: resolver_quantitativa("efeito", minimo=10, genes=2),
        lambda: resolver_quantitativa("cruzamento", genotipo1="AaBb"),
        lambda: resolver_efeito(10, 20),
        lambda: resolver_efeito(10, 20, genes=2, fenotipos=5),
        lambda: resolver_efeito(20, 10, genes=2),
        lambda: resolver_efeito(10, 20, fenotipos=6),
        lambda: resolver_efeito(10, 20, genes=2, alelos=5),
        lambda: resolver_sexo("influenciada", "Cc"),
        lambda: resolver_sexo("influenciada", "CcDd", "CcDd"),
        lambda: resolver_sintese("AUG", "molde"),
        lambda: resolver_sintese("ATG", "rnam"),
        lambda: resolver_sintese("AT"),
        lambda: resolver_sintese("- -"),
        lambda: resolver_sintese("CCCCCC", "rnam", "aug"),
        lambda: resolver_chargaff("A", 51),
        lambda: resolver_chargaff("A", 20, 101),
        lambda: resolver_chargaff("A", 33.3, 10),
    ],
)
def test_dados_invalidos(calcular):
    with pytest.raises(ErroCalculo):
        calcular()


def test_limite_de_tamanho():
    cliente = TestClient(app, raise_server_exceptions=False)
    for rota, corpo in [
        ("sintese-proteica", {"sequencia": "A" * 301}),
        ("gametas", {"genotipo": "AaBbCcDdEeFfGgHhIiJjKk"}),
        ("alelos-multiplos", {"genotipo1": "C/x", "genotipo2": "C/c"}),
    ]:
        r = cliente.post(f"/genetica/{rota}", json=corpo)
        assert r.status_code == 422 and r.json()["erro"]
