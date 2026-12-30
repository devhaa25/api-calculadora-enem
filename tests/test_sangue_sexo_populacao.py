import pytest

from app.comum.modelos import ErroCalculo
from app.genetica import hardy_weinberg, ligada_ao_sexo, sangue


@pytest.mark.parametrize(
    "mae, pai, tipos",
    [
        ("Ai", "Bi", {"A": "1/4", "B": "1/4", "AB": "1/4", "O": "1/4"}),
        ("IAi", "IAi", {"A": "3/4", "O": "1/4"}),
        ("AB", "ii", {"A": "1/2", "B": "1/2"}),
        ("AB", "O", {"A": "1/2", "B": "1/2"}),
        ("IAIB", "BA", {"A": "1/4", "AB": "1/2", "B": "1/4"}),
        ("AO", "OO", {"A": "1/2", "O": "1/2"}),
    ],
)
def test_abo(mae, pai, tipos):
    assert sangue.resolver(mae, pai).valores["tipos"] == tipos


def test_rh():
    v = sangue.resolver("ii", "ii", "rr", "Rr").valores
    assert v["tipos"] == {"O+": "1/2", "O-": "1/2"}
    assert v["risco_eritroblastose"]
    assert not sangue.resolver("ii", "ii", "Rr", "rr").valores["risco_eritroblastose"]
    assert not sangue.resolver("ii", "ii", "rr", "rr").valores["risco_eritroblastose"]


@pytest.mark.parametrize(
    "mae, pai, heranca, filhas, filhos, total",
    [
        ("XAXa", "XAY", "recessiva", "0", "1/2", "1/4"),
        ("XaXA", "XaY", "recessiva", "1/2", "1/2", "1/2"),
        ("XdXd", "XDY", "recessiva", "0", "1", "1/2"),
        ("XHXH", "XhY", "recessiva", "0", "0", "0"),
        ("XaXa", "XAY", "dominante", "1", "0", "1/2"),
        ("XAXa", "XaY", "dominante", "1/2", "1/2", "1/2"),
    ],
)
def test_ligada_ao_sexo(mae, pai, heranca, filhas, filhos, total):
    v = ligada_ao_sexo.resolver(mae, pai, heranca).valores
    assert (v["afetadas_entre_filhas"], v["afetados_entre_filhos"], v["afetados_total"]) == (filhas, filhos, total)


@pytest.mark.parametrize("dado", [{"p": 0.8}, {"q": 0.2}, {"recessivos": 0.04}, {"dominantes": 0.96}])
def test_hardy_weinberg(dado):
    v = hardy_weinberg.resolver(**dado, populacao=1000).valores
    assert (v["p"], v["q"]) == pytest.approx((0.8, 0.2))
    assert v["esperados"] == pytest.approx({"AA": 640, "Aa": 320, "aa": 40})


@pytest.mark.parametrize(
    "calcular",
    [
        lambda: sangue.resolver("A", "ii"),
        lambda: sangue.resolver("AC", "ii"),
        lambda: sangue.resolver("", "ii"),
        lambda: sangue.resolver("ii", "ii", "rr"),
        lambda: sangue.resolver("ii", "ii", "rr", "R"),
        lambda: ligada_ao_sexo.resolver("XAY", "XAXa"),
        lambda: ligada_ao_sexo.resolver("XAXa", "XBY"),
        lambda: ligada_ao_sexo.resolver("Aa", "AY"),
        lambda: hardy_weinberg.resolver(),
        lambda: hardy_weinberg.resolver(p=0.5, q=0.5),
        lambda: hardy_weinberg.resolver(recessivos=4),
        lambda: hardy_weinberg.resolver(q=-0.1),
    ],
)
def test_dados_invalidos(calcular):
    with pytest.raises(ErroCalculo):
        calcular()
