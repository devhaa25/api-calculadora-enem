"""Análise combinatória e probabilidade."""

from fractions import Fraction
from itertools import combinations
from math import comb, factorial, perm, prod
from typing import Literal

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Resposta
from app.matematica.texto import fracao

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
            explicacao = "Use em anagramas com letras repetidas. Divide-se pelos fatoriais porque trocar elementos iguais não cria uma ordem nova."
        else:
            titulo, formula = "Permutação simples", "Pₙ = n!"
            conta = f"P = {n}! = {numero(total)}"
            explicacao = "Use quando todos os elementos entram e só muda a ordem, como em filas e anagramas sem letras repetidas."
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
            explicacao = "Escolher A e depois B é diferente de escolher B e depois A, como nos lugares de um pódio."
        else:
            total, titulo, formula = comb(n, p), "Combinação simples", "C(n,p) = n! / [p!·(n - p)!]"
            passos = [
                formula,
                f"n! / (n - p)! = {fatores} = {numero(arranjos)}",
                f"C({n},{p}) = {numero(arranjos)} / {p}! = {numero(arranjos)} / {numero(factorial(p))} = {numero(total)}",
            ]
            explicacao = "O grupo A e B é o mesmo que B e A. Por isso se divide por p!, o número de ordens de cada grupo."
    return Resposta(
        materia="matematica", titulo=titulo, resultado=f"{numero(total)} possibilidade{'' if total == 1 else 's'}", formula=formula,
        dados=dados, passos=passos, explicacao=explicacao, valores={"total": total},
    )


def _passos_da_combinacao(n: int, k: int) -> list[str]:
    """Mostra de onde sai o C(n,k) e, quando são poucas, escreve todas as ordens."""
    total = numero(comb(n, k))
    if k in (0, n):
        return [f"C({n},{k}) = 1: só existe uma ordem, com {'todos os fracassos' if k == 0 else 'todos os sucessos'}"]
    # Simplificar pelo maior fatorial deixa a conta curta: 4! / (1!·3!) = 4 / 1.
    menor = min(k, n - k)
    conta = f"C({n},{k}) = {n}! / ({k}!·{n - k}!)"
    if menor <= 6:
        cima = "·".join(str(n - i) for i in range(menor))
        baixo = "·".join(str(menor - i) for i in range(menor))
        conta += f" = {cima} / ({baixo})" if menor > 1 else f" = {cima}"
    passos = [conta if conta.endswith(f"= {total}") else f"{conta} = {total}"]
    if n <= 6 and comb(n, k) <= 10:
        ordens = ["".join("S" if i in lugares else "F" for i in range(n)) for lugares in combinations(range(n), k)]
        passos.append(f"As ordens são: {', '.join(ordens)} (S = sucesso, F = fracasso)")
    return passos


def resolver_binomial(n: int, k: int, p: float) -> Resposta:
    if not 1 <= n <= 1000 or not 0 <= k <= n:
        raise ErroCalculo("n deve ir de 1 a 1000 e k, de 0 até n.")
    if not 0 <= p <= 1:
        raise ErroCalculo("A probabilidade p vai de 0 a 1. Para porcentagens, divida por 100.")
    fp = fracao(p)
    q = 1 - fp
    def quantos(numero_de: int, nome: str) -> str:
        return f"{numero_de} {nome}{'' if numero_de == 1 else 's'}"

    exata = fp**k * q ** (n - k)
    cada, resultado = float(exata), float(comb(n, k) * exata)
    potencias = f"{numero(p)}^{k}·{numero(q)}^{n - k}"
    # Abaixo de 10^-300, o computador perde os algarismos e depois arredonda para zero.
    if 0 < exata < Fraction(1, 10**300):
        chance = f"A chance de cada ordem é {potencias}, um número menor que 10^-300, igual para todas"
        conta = f"{numero(comb(n, k))}·{potencias}"
    else:
        chance = f"A chance de cada ordem é {potencias} = {numero(cada)}, igual para todas"
        conta = f"{numero(comb(n, k))}·{numero(cada)}"
    escrito = f"{numero(resultado)}" if resultado or not exata else None
    return Resposta(
        materia="matematica",
        titulo="Probabilidade binomial",
        resultado=f"P = {escrito} = {numero(resultado * 100)}%" if escrito else "P menor que 10^-300: praticamente impossível",
        formula="P = C(n,k)·p^k·(1 - p)^(n - k); C(n,k) = n! / [k!·(n - k)!]",
        dados={"n": str(n), "k": str(k), "p": numero(p)},
        passos=[
            f"Chance de sucesso: p = {numero(p)}; chance de fracasso: 1 - p = {numero(q)}",
            f"São {quantos(k, 'sucesso')} e {quantos(n - k, 'fracasso')}, que podem sair em ordens diferentes. A combinação C({n},{k}) conta quantas",
            *_passos_da_combinacao(n, k),
            chance,
            f"Somando todas as ordens: P = {conta}" + (f" = {escrito}" if escrito else ", que ainda é menor que 10^-300"),
        ],
        explicacao=f"Use quando as tentativas são independentes e têm todas a mesma probabilidade p. Aqui, são exatamente {k} sucesso(s) em {n} tentativa(s).",
        valores={"probabilidade": resultado},
    )
