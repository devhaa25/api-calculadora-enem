"""PA e PG: com 3 dos 4 dados (a1, an, n e razão), encontra o que falta e a soma."""

from fractions import Fraction
from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import numero, par, para_float
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.matematica.texto import fracao

MAX_N_PG = 1000
TERMOS_EXIBIDOS = 10


def _ler(razao: str, **dados: float | None) -> dict[str, Fraction]:
    lidos = {nome: fracao(valor) for nome, valor in dados.items() if valor is not None}
    if len(lidos) != 3:
        raise ErroCalculo(f"Informe exatamente 3 dos 4 dados: a1, an, n e {razao}.")
    if "n" in lidos and (lidos["n"] < 1 or lidos["n"].denominator != 1):
        raise ErroCalculo("O número de termos (n) deve ser um inteiro maior que zero.")
    return lidos


def _montar(titulo: str, formula: str, razao: str, dados: dict[str, Fraction], passos: list[str],
            solucoes: list[dict], explicacao: str) -> Resposta:
    falta = ({"a1", "an", "n", razao} - set(dados)).pop()
    nomes = {"a1": "a₁", "an": "aₙ"}
    partes = [f"{nomes.get(falta, falta)} = {numero(s[falta])}" for s in solucoes]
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
    termos = [para_float(g["a1"] + i * g["r"]) for i in range(min(int(g["n"]), TERMOS_EXIBIDOS))]
    tipo = "crescente" if g["r"] > 0 else "decrescente" if g["r"] < 0 else "constante"
    solucao = {k: para_float(g[k]) for k in ("a1", "an", "r")}
    solucao |= {"n": int(g["n"]), "soma": para_float(soma), "primeiros_termos": termos}
    return _montar(
        "Progressão aritmética (PA)", "aₙ = a₁ + (n - 1)·r", "r", dados, passos, [solucao],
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

    # A soma vai em `valores`; os passos dela ficam no cálculo do somatório.
    solucoes = [_somar_pg(caso, []) for caso in casos]

    explicacao = "Na PG, cada termo é o anterior multiplicado pela razão q."
    if len(solucoes) > 1:
        explicacao += " Como o expoente é par, há duas razões possíveis; use o enunciado para escolher."
    return _montar(
        "Progressão geométrica (PG)", "aₙ = a₁·q^(n - 1)", "q", dados, passos,
        solucoes, explicacao,
    )


def _soma_pa(dados: dict[str, Fraction]) -> tuple[dict[str, Fraction], list[str]]:
    g, passos = dict(dados), ["Soma dos termos: Sₙ = (a₁ + aₙ)·n / 2"]
    if "soma" not in g:
        g["soma"] = (g["a1"] + g["an"]) * g["n"] / 2
        passos.append(f"Sₙ = ({numero(g['a1'])} + {par(g['an'])})·{g['n']} / 2 = {numero(g['soma'])}")
    elif "n" not in g:
        if g["a1"] + g["an"] == 0:
            raise ErroCalculo("Com a₁ + aₙ = 0, a soma é zero para qualquer n: não dá para achar n.")
        g["n"] = 2 * g["soma"] / (g["a1"] + g["an"])
        if g["n"] < 1 or g["n"].denominator != 1:
            raise ErroCalculo("Não existe PA com esses valores: n não seria um inteiro positivo.")
        passos.append(f"n = 2·Sₙ / (a₁ + aₙ) = 2·{par(g['soma'])} / ({numero(g['a1'])} + {par(g['an'])}) = {g['n']}")
    else:
        falta, outro, nome, dado = ("a1", "an", "a₁", "aₙ") if "a1" not in g else ("an", "a1", "aₙ", "a₁")
        g[falta] = 2 * g["soma"] / g["n"] - g[outro]
        passos.append(f"{nome} = 2·Sₙ / n - {dado} = 2·{par(g['soma'])} / {g['n']} - {par(g[outro])} = {numero(g[falta])}")
    if g["n"] == 1 and g["a1"] != g["an"]:
        raise ErroCalculo("Com um único termo, a₁, aₙ e Sₙ são iguais. Confira os valores.")
    return g, passos


def _soma_pg(dados: dict[str, Fraction]) -> tuple[dict[str, Fraction], list[str]]:
    if "razao" not in dados:
        raise ErroCalculo("Na soma da PG, informe a razão q. Para achar q, use o termo geral.")
    g, q = dict(dados), dados["razao"]
    if q == 0 or g.get("a1") == 0:
        raise ErroCalculo("Na PG, use a₁ e q diferentes de zero.")
    if g.get("n", 1) > MAX_N_PG:
        raise ErroCalculo(f"O limite é de {MAX_N_PG} termos na PG.")
    constante = q == 1
    passos = ["Com q = 1, todos os termos são iguais: Sₙ = a₁·n" if constante else "Soma dos termos: Sₙ = a₁·(q^n - 1) / (q - 1)"]
    if "n" not in g:
        # Soma um termo por vez até chegar ao valor informado.
        soma, termo = Fraction(0), g["a1"]
        infinita = g["a1"] / (1 - q) if abs(q) < 1 else None
        # A tolerância aceita a soma infinita digitada com poucas casas, como 1,333333.
        perto = lambda valor: infinita is not None and abs(valor - infinita) <= abs(infinita) / 10**6
        for n in range(1, MAX_N_PG + 1):
            soma += termo
            # Perto da soma infinita, só vale a igualdade exata: as somas de vários n são quase iguais.
            if soma == g["soma"] or not perto(g["soma"]) and abs(soma - g["soma"]) <= abs(g["soma"]) / 10**9:
                g["n"] = Fraction(n)
                break
            termo *= q
        else:
            if perto(g["soma"]):
                raise ErroCalculo("Esse valor é a soma infinita dessa PG: a soma chega cada vez mais perto dele, mas nenhum número de termos dá exatamente esse valor.")
            raise ErroCalculo(f"Nenhuma soma de até {MAX_N_PG} termos dessa PG dá esse valor.")
        if constante:
            passos.append(f"n = Sₙ / a₁ = {numero(g['soma'])} / {par(g['a1'])} = {g['n']}")
        else:
            potencia = g["soma"] * (q - 1) / g["a1"] + 1
            passos += [
                f"q^n = Sₙ·(q - 1) / a₁ + 1 = {numero(g['soma'])}·({numero(q)} - 1) / {par(g['a1'])} + 1 = {numero(para_float(potencia))}",
                f"{par(q)}^{g['n']} dá esse valor, então n = {g['n']}",
            ]
        return g, passos
    n = g["n"]
    fator = n if constante else (q ** int(n) - 1) / (q - 1)
    if "soma" not in g:
        g["soma"] = g["a1"] * fator
        conta = f"{numero(g['a1'])}·{n}" if constante else f"{par(g['a1'])}·({par(q)}^{n} - 1) / ({numero(q)} - 1)"
        passos.append(f"Sₙ = {conta} = {numero(para_float(g['soma']))}")
    else:
        if fator == 0:
            raise ErroCalculo("Com q = -1 e n par, a soma é sempre zero: não dá para achar a₁.")
        g["a1"] = g["soma"] / fator
        conta = f"Sₙ / n = {numero(g['soma'])} / {n}" if constante else (
            f"Sₙ·(q - 1) / (q^n - 1) = {numero(g['soma'])}·({numero(q)} - 1) / ({par(q)}^{n} - 1)")
        passos.append(f"a₁ = {conta} = {numero(para_float(g['a1']))}")
    return g, passos


def resolver_soma(tipo: Literal["aritmetica", "geometrica"], **informados: float | None) -> Resposta:
    """Somatório: 3 dos 4 dados. Na PA, Sₙ, a₁, aₙ e n; na PG, Sₙ, a₁, q e n."""
    pa = tipo == "aritmetica"
    nomes = {"soma": "Sₙ", "a1": "a₁", **({"an": "aₙ"} if pa else {"razao": "q"}), "n": "n"}
    dados = {k: fracao(informados[k]) for k in nomes if informados.get(k) is not None}
    if len(dados) != 3:
        raise ErroCalculo(f"Preencha exatamente 3 dos 4 valores: {', '.join(nomes.values())}.")
    g, passos = _soma_pa(dados) if pa else _soma_pg(dados)
    falta = next(k for k in nomes if k not in dados)
    resultado = f"{nomes[falta]} = {numero(para_float(g[falta]))}"
    valores = {k: para_float(g[k]) for k in nomes} | {"n": int(g["n"])}
    if not pa and abs(g["razao"]) < 1:
        infinita = para_float(g["a1"] / (1 - g["razao"]))
        passos.append(f"Como |q| < 1, a soma infinita existe: S = a₁ / (1 - q) = {numero(para_float(g['a1']))} / (1 - {par(g['razao'])}) = {numero(infinita)}")
        resultado += f"; Soma infinita = {numero(infinita)}"
        valores["soma_infinita"] = infinita
    return Resposta(
        materia="matematica",
        titulo=f"Soma dos termos da {'PA' if pa else 'PG'}",
        resultado=resultado,
        formula="Sₙ = (a₁ + aₙ)·n / 2" if pa else "Sₙ = a₁·(q^n - 1) / (q - 1)",
        dados={nomes[k]: numero(v) for k, v in dados.items()},
        passos=passos,
        explicacao=(
            "Na PA, o primeiro termo mais o último dá o mesmo que o segundo mais o penúltimo, e assim por diante. Somando aos pares, cada par vale a₁ + aₙ, e o número de pares é a metade de n." if pa
            else "Multiplicar a soma por q e subtrair a original cancela quase todos os termos: sobra a₁·(q^n - 1)."
        ),
        valores=valores,
    )


def resolver(tipo: Literal["aritmetica", "geometrica"], calcular: Literal["termo", "soma"] = "termo",
             a1: Numero | None = None, an: Numero | None = None,
             n: Annotated[int, Field(ge=1, le=1_000_000)] | None = None, razao: Numero | None = None,
             soma: Numero | None = None) -> Resposta:
    if calcular == "soma":
        return resolver_soma(tipo, soma=soma, a1=a1, an=an, n=n, razao=razao)
    if tipo == "aritmetica":
        return resolver_pa(a1, an, n, razao)
    return resolver_pg(a1, an, n, razao)
