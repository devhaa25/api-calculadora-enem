"""Análise combinatória e probabilidade."""

from fractions import Fraction
from math import comb, factorial, perm, prod
from typing import Literal

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Resposta

MAX_N = 170  # 170! é o maior fatorial que cabe em float


def resolver_contagem(
    tipo: Literal["permutacao", "arranjo", "combinacao"], n: int, p: int | None = None, repeticoes: list[int] | None = None
) -> Resposta:
    if not 0 <= n <= MAX_N:
        raise ErroCalculo(f"n deve ser um inteiro de 0 a {MAX_N}.")
    dados = {"n": str(n)}
    if tipo == "permutacao":
        repeticoes = repeticoes or []
        if any(r < 1 for r in repeticoes) or sum(repeticoes) > n:
            raise ErroCalculo("As repetições devem ser positivas e sua soma não pode passar de n.")
        total = factorial(n) // prod(factorial(r) for r in repeticoes)
        if repeticoes:
            dados["repetições"] = "; ".join(map(str, repeticoes))
            titulo, formula = "Permutação com repetição", "P = n! / (a!·b!·...)"
            conta = f"P = {n}! / ({'·'.join(f'{r}!' for r in repeticoes)}) = {numero(total)}"
            explicacao = "Conta as ordens possíveis dos n elementos. Divide-se pelos fatoriais porque trocar elementos iguais não cria uma ordem nova."
        else:
            titulo, formula = "Permutação simples", "Pₙ = n!"
            conta = f"P = {n}! = {numero(total)}"
            explicacao = "Conta de quantas formas é possível ordenar todos os n elementos."
        passos = [formula, conta]
    else:
        if p is None or not 0 <= p <= n:
            raise ErroCalculo("Informe p, um inteiro de 0 até n.")
        dados["p"] = str(p)
        arranjos = perm(n, p)
        fatores = "·".join(str(n - i) for i in range(p)) if 0 < p <= 8 else f"{n}! / {n - p}!"
        if tipo == "arranjo":
            total, titulo, formula = arranjos, "Arranjo simples", "A(n,p) = n! / (n - p)!"
            passos = [formula, f"A({n},{p}) = {n}! / ({n} - {p})! = {fatores} = {numero(total)}"]
            explicacao = "No arranjo, a ordem importa: escolher A e depois B é diferente de escolher B e depois A."
        else:
            total, titulo, formula = comb(n, p), "Combinação simples", "C(n,p) = n! / [p!·(n - p)!]"
            passos = [
                formula,
                f"n! / (n - p)! = {fatores} = {numero(arranjos)}",
                f"C({n},{p}) = {numero(arranjos)} / {p}! = {numero(arranjos)} / {numero(factorial(p))} = {numero(total)}",
            ]
            explicacao = "Na combinação, a ordem não importa: o grupo A e B é o mesmo que B e A."
    return Resposta(
        materia="matematica", titulo=titulo, resultado=f"{numero(total)} possibilidades", formula=formula,
        dados=dados, passos=passos, explicacao=explicacao, valores={"total": total},
    )


def resolver_probabilidade(favoraveis: int, total: int) -> Resposta:
    if total < 1 or not 0 <= favoraveis <= total:
        raise ErroCalculo("O total deve ser maior que zero e os casos favoráveis devem ir de 0 até o total.")
    p = Fraction(favoraveis, total)
    return Resposta(
        materia="matematica",
        titulo="Probabilidade",
        resultado=f"P = {p} = {numero(p * 100)}%",
        formula="P = casos favoráveis / casos possíveis",
        dados={"favoráveis": str(favoraveis), "possíveis": str(total)},
        passos=[
            f"P = {favoraveis} / {total} = {p}",
            f"Em decimal: {numero(p)}, ou {numero(p * 100)}%",
            f"Probabilidade de não ocorrer: 1 - {p} = {1 - p}",
        ],
        explicacao="A fórmula vale quando todos os casos possíveis têm a mesma chance de ocorrer.",
        valores={"fracao": str(p), "decimal": float(p), "complementar": float(1 - p)},
    )


def resolver_binomial(n: int, k: int, p: float) -> Resposta:
    if not 1 <= n <= 1000 or not 0 <= k <= n:
        raise ErroCalculo("n deve ir de 1 a 1000 e k, de 0 até n.")
    if not 0 <= p <= 1:
        raise ErroCalculo("A probabilidade p vai de 0 a 1. Para porcentagens, divida por 100.")
    fp = Fraction(str(p))
    q = 1 - fp
    resultado = float(comb(n, k) * fp**k * q ** (n - k))
    return Resposta(
        materia="matematica",
        titulo="Probabilidade binomial",
        resultado=f"P = {numero(resultado)} = {numero(resultado * 100)}%",
        formula="P = C(n,k)·p^k·(1 - p)^(n - k)",
        dados={"n": str(n), "k": str(k), "p": numero(p)},
        passos=[
            f"Probabilidade de fracasso: 1 - {numero(p)} = {numero(q)}",
            f"Formas de distribuir os sucessos: C({n},{k}) = {numero(comb(n, k))}",
            f"P = {numero(comb(n, k))}·{numero(p)}^{k}·{numero(q)}^{n - k} = {numero(resultado)}",
        ],
        explicacao=f"É a chance de obter exatamente {k} sucesso(s) em {n} tentativa(s) independentes, todas com a mesma probabilidade p.",
        valores={"probabilidade": resultado},
    )
