"""PA e PG: com 3 dos 4 dados (a1, an, n e razão), encontra o que falta e a soma."""

from fractions import Fraction
from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import numero, par, para_float
from app.comum.modelos import ErroCalculo, Numero, Resposta

MAX_N_PG = 1000
TERMOS_EXIBIDOS = 10


def _ler(razao: str, **dados: float | None) -> dict[str, Fraction]:
    lidos = {nome: Fraction(str(valor)) for nome, valor in dados.items() if valor is not None}
    if len(lidos) != 3:
        raise ErroCalculo(f"Informe exatamente 3 dos 4 dados: a1, an, n e {razao}.")
    if "n" in lidos and (lidos["n"] < 1 or lidos["n"].denominator != 1):
        raise ErroCalculo("O número de termos (n) deve ser um inteiro maior que zero.")
    return lidos


def _montar(titulo: str, formula: str, razao: str, dados: dict[str, Fraction], passos: list[str],
            solucoes: list[dict], explicacao: str) -> Resposta:
    falta = ({"a1", "an", "n", razao} - set(dados)).pop()
    nomes = {"a1": "a₁", "an": "aₙ"}
    partes = []
    for s in solucoes:
        # Com duas razões possíveis, cada par de valores fica junto.
        ligacao = " e " if len(solucoes) > 1 else "; "
        texto = f"{nomes.get(falta, falta)} = {numero(s[falta])}{ligacao}Sₙ = {numero(s['soma'])}"
        if s.get("soma_infinita") is not None:
            texto += f" (soma infinita = {numero(s['soma_infinita'])})"
        partes.append(texto)
    return Resposta(
        materia="matematica",
        titulo=titulo,
        resultado="; ou ".join(partes),
        formula=formula,
        dados={nomes.get(k, k): numero(v) for k, v in dados.items()},
        passos=passos,
        explicacao=explicacao,
        valores={"solucoes": solucoes},
    )


def resolver_pa(a1: float | None = None, an: float | None = None,
                n: int | None = None, r: float | None = None) -> Resposta:
    dados = _ler("r", a1=a1, an=an, n=n, r=r)
    g = dict(dados)
    passos = ["Termo geral: aₙ = a₁ + (n - 1)·r"]
    if "an" not in g:
        g["an"] = g["a1"] + (g["n"] - 1) * g["r"]
        passos.append(f"aₙ = {numero(g['a1'])} + ({g['n']} - 1)·{par(g['r'])} = {numero(g['an'])}")
    elif "a1" not in g:
        g["a1"] = g["an"] - (g["n"] - 1) * g["r"]
        passos.append(f"a₁ = aₙ - (n - 1)·r = {numero(g['an'])} - ({g['n']} - 1)·{par(g['r'])} = {numero(g['a1'])}")
    elif "r" not in g:
        if g["n"] == 1:
            raise ErroCalculo("Com um único termo não é possível achar a razão.")
        g["r"] = (g["an"] - g["a1"]) / (g["n"] - 1)
        passos.append(
            f"r = (aₙ - a₁) / (n - 1) = ({numero(g['an'])} - {par(g['a1'])}) / ({g['n']} - 1) = {numero(g['r'])}"
        )
    else:
        if g["r"] == 0:
            raise ErroCalculo("Com razão zero todos os termos são iguais: não dá para achar n.")
        g["n"] = (g["an"] - g["a1"]) / g["r"] + 1
        if g["n"] < 1 or g["n"].denominator != 1:
            raise ErroCalculo("O valor de an não pertence a essa PA: n não seria um inteiro positivo.")
        passos.append(
            f"n = (aₙ - a₁) / r + 1 = ({numero(g['an'])} - {par(g['a1'])}) / {par(g['r'])} + 1 = {g['n']}"
        )

    soma = (g["a1"] + g["an"]) * g["n"] / 2
    passos += [
        "Soma: Sₙ = (a₁ + aₙ)·n / 2",
        f"Sₙ = ({numero(g['a1'])} + {par(g['an'])})·{g['n']} / 2 = {numero(soma)}",
    ]
    termos = [para_float(g["a1"] + i * g["r"]) for i in range(min(int(g["n"]), TERMOS_EXIBIDOS))]
    tipo = "crescente" if g["r"] > 0 else "decrescente" if g["r"] < 0 else "constante"
    solucao = {k: para_float(g[k]) for k in ("a1", "an", "r")}
    solucao |= {"n": int(g["n"]), "soma": para_float(soma), "primeiros_termos": termos}
    return _montar(
        "Progressão aritmética (PA)", "aₙ = a₁ + (n - 1)·r; Sₙ = (a₁ + aₙ)·n / 2", "r", dados, passos, [solucao],
        f"Na PA, cada termo é o anterior somado à razão r. Como r = {numero(g['r'])}, a PA é {tipo}.",
    )


def _achar_n_pg(a1: Fraction, an: Fraction, q: Fraction) -> Fraction:
    if abs(q) == 1:
        raise ErroCalculo("Com razão 1 ou -1 os termos se repetem: não dá para achar n.")
    termo = a1
    for n in range(1, MAX_N_PG + 1):
        # A tolerância aceita valores de an arredondados em float.
        if abs(termo - an) <= abs(an) / 10**9:
            return Fraction(n)
        # Os módulos só crescem (|q| > 1) ou só diminuem (|q| < 1).
        if (abs(termo) > abs(an)) == (abs(q) > 1):
            break
        termo *= q
    raise ErroCalculo(f"O valor de an não aparece nos {MAX_N_PG} primeiros termos dessa PG.")


def _achar_razoes_pg(a1: Fraction, an: Fraction, n: Fraction) -> list[Fraction]:
    k = int(n) - 1
    if k == 0:
        raise ErroCalculo("Com um único termo não é possível achar a razão.")
    quociente = an / a1
    if quociente < 0 and k % 2 == 0:
        raise ErroCalculo("Não existe razão real: seria a raiz de índice par de um número negativo.")
    aproximada = Fraction(para_float(abs(quociente)) ** (1 / k))
    # Recupera a razão exata (como 3 ou 1/2) quando ela existe.
    exata = aproximada.limit_denominator(1000)
    modulo = exata if exata**k == abs(quociente) else aproximada
    if k % 2 == 0:
        return [modulo, -modulo]
    return [modulo if quociente > 0 else -modulo]


def _somar_pg(g: dict[str, Fraction], passos: list[str]) -> dict:
    a1, q, n = g["a1"], g["q"], g["n"]
    infinita = None
    if q == 1:
        soma = a1 * n
        passos.append(f"Soma com q = 1: Sₙ = a₁·n = {numero(a1)}·{n} = {numero(para_float(soma))}")
    else:
        soma = a1 * (q ** int(n) - 1) / (q - 1)
        passos += [
            "Soma: Sₙ = a₁·(qⁿ - 1) / (q - 1)",
            f"Sₙ = {par(a1)}·({par(q)}^{n} - 1) / ({numero(q)} - 1) = {numero(para_float(soma))}",
        ]
        if abs(q) < 1:
            infinita = para_float(a1 / (1 - q))
            passos.append(
                f"Como |q| < 1, a soma infinita existe: S = a₁ / (1 - q) = "
                f"{numero(a1)} / (1 - {par(q)}) = {numero(infinita)}"
            )
    termos = [para_float(a1 * q**i) for i in range(min(int(n), TERMOS_EXIBIDOS))]
    return {
        "a1": para_float(a1), "an": para_float(g["an"]), "q": para_float(q), "n": int(n),
        "soma": para_float(soma), "soma_infinita": infinita, "primeiros_termos": termos,
    }


def resolver_pg(a1: float | None = None, an: float | None = None,
                n: int | None = None, q: float | None = None) -> Resposta:
    dados = _ler("q", a1=a1, an=an, n=n, q=q)
    if any(dados.get(k) == 0 for k in ("a1", "an", "q")):
        raise ErroCalculo("Na PG, use a1, an e q diferentes de zero.")
    if dados.get("n", 1) > MAX_N_PG:
        raise ErroCalculo(f"O limite é de {MAX_N_PG} termos na PG.")

    g = dict(dados)
    passos = ["Termo geral: aₙ = a₁·q^(n - 1)"]
    if "an" not in g:
        g["an"] = g["a1"] * g["q"] ** int(g["n"] - 1)
        passos.append(f"aₙ = {numero(g['a1'])}·{par(g['q'])}^({g['n']} - 1) = {numero(para_float(g['an']))}")
    elif "a1" not in g:
        g["a1"] = g["an"] / g["q"] ** int(g["n"] - 1)
        passos.append(
            f"a₁ = aₙ / q^(n - 1) = {numero(g['an'])} / {par(g['q'])}^({g['n']} - 1) = {numero(para_float(g['a1']))}"
        )
    elif "n" not in g:
        g["n"] = _achar_n_pg(g["a1"], g["an"], g["q"])
        passos += [
            f"q^(n - 1) = aₙ / a₁ = {numero(g['an'])} / {par(g['a1'])} = {numero(para_float(g['an'] / g['a1']))}",
            f"{par(g['q'])}^{g['n'] - 1} dá esse valor, então n - 1 = {g['n'] - 1} e n = {g['n']}",
        ]

    if "q" in g:
        casos = [g]
    else:
        razoes = _achar_razoes_pg(g["a1"], g["an"], g["n"])
        passos += [
            f"q^(n - 1) = aₙ / a₁, então q^{g['n'] - 1} = {numero(g['an'])} / {par(g['a1'])} = "
            f"{numero(g['an'] / g['a1'])}",
            "q = " + " ou q = ".join(numero(q_) for q_ in razoes),
        ]
        casos = [{**g, "q": q_} for q_ in razoes]

    solucoes = []
    for caso in casos:
        if len(casos) > 1:
            passos.append(f"Para q = {numero(caso['q'])}:")
        solucoes.append(_somar_pg(caso, passos))

    explicacao = "Na PG, cada termo é o anterior multiplicado pela razão q."
    if len(solucoes) > 1:
        explicacao += " Como o expoente é par, há duas razões possíveis; use o enunciado para escolher."
    return _montar(
        "Progressão geométrica (PG)", "aₙ = a₁·q^(n - 1); Sₙ = a₁·(qⁿ - 1) / (q - 1)", "q", dados, passos,
        solucoes, explicacao,
    )


def resolver(tipo: Literal["aritmetica", "geometrica"], a1: Numero | None = None, an: Numero | None = None,
             n: Annotated[int, Field(ge=1, le=1_000_000)] | None = None, razao: Numero | None = None) -> Resposta:
    if tipo == "aritmetica":
        return resolver_pa(a1, an, n, razao)
    return resolver_pg(a1, an, n, razao)
