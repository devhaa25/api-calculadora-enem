"""MMC, MDC, divisores e regra de três."""

from fractions import Fraction
from math import gcd, lcm, prod
from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import exato, numero, para_float
from app.comum.modelos import ErroCalculo, Lista, Numero, Resposta
from app.comum.validacao import exigir_positivos
from app.matematica.texto import fracao, potencia

Inteiros = Annotated[list[Annotated[int, Field(ge=1, le=10**9)]], Field(min_length=2, max_length=10)]


def _fatorar(n: int) -> dict[int, int]:
    fatores, primo = {}, 2
    while primo * primo <= n:
        while n % primo == 0:
            fatores[primo] = fatores.get(primo, 0) + 1
            n //= primo
        primo += 1
    if n > 1:
        fatores[n] = fatores.get(n, 0) + 1
    return fatores


def _produto(fatores: dict[int, int]) -> str:
    return "·".join(potencia(str(p), e) for p, e in sorted(fatores.items()) if e) or "1"


def resolver_mmc_mdc(numeros: Inteiros) -> Resposta:
    if len(numeros) < 2 or any(n < 1 for n in numeros):
        raise ErroCalculo("Informe pelo menos dois números inteiros maiores que zero.")
    fatoracoes = [_fatorar(n) for n in numeros]
    primos = sorted(set().union(*fatoracoes))
    maiores = {p: max(f.get(p, 0) for f in fatoracoes) for p in primos}
    menores = {p: min(f.get(p, 0) for f in fatoracoes) for p in primos}
    mmc, mdc = lcm(*numeros), gcd(*numeros)
    return Resposta(
        materia="matematica",
        titulo="MMC e MDC",
        resultado=f"MMC = {mmc}; MDC = {mdc}",
        formula="MMC: todos os primos, com o maior expoente; MDC: só os primos comuns, com o menor expoente",
        dados={"números": "; ".join(map(str, numeros))},
        passos=[
            *(f"Fatorando: {n} = {_produto(f)}" for n, f in zip(numeros, fatoracoes)),
            f"MMC = {_produto(maiores)} = {mmc}",
            f"MDC = {_produto(menores)} = {mdc}"
            + ("" if mdc > 1 else ". Não há fator primo comum a todos os números."),
        ],
        explicacao=(
            "O MMC é o menor número divisível por todos: serve para saber quando eventos periódicos voltam a coincidir. "
            "O MDC é o maior número que divide todos: serve para repartir em partes iguais do maior tamanho possível."
        ),
        valores={"mmc": mmc, "mdc": mdc, "fatoracoes": [{str(p): e for p, e in f.items()} for f in fatoracoes]},
    )


def resolver_divisores(numero_inteiro: Annotated[int, Field(ge=1, le=10**9)]) -> Resposta:
    valor = numero_inteiro
    fatores = _fatorar(valor)
    divisores = [1]
    for primo, expoente in fatores.items():
        divisores = [d * primo**e for d in divisores for e in range(expoente + 1)]
    divisores.sort()
    quantidade = len(divisores)
    primo = quantidade == 2
    passos = [f"Fatorando: {valor} = {_produto(fatores)}"]
    if fatores:
        somados = "·".join(f"({e} + 1)" for _, e in sorted(fatores.items()))
        passos.append(f"Quantidade de divisores: some 1 a cada expoente e multiplique: {somados} = {quantidade}")
    mostrados = divisores if quantidade <= 40 else [*divisores[:20], "…", *divisores[-5:]]
    passos.append(f"Divisores: {'; '.join(map(str, mostrados))}")
    tipo = "é primo" if primo else "não é primo nem composto" if valor == 1 else "é composto"
    return Resposta(
        materia="matematica",
        titulo="Fatoração e divisores",
        resultado=f"{valor} = {_produto(fatores)}; {quantidade} divisor{'es' if quantidade > 1 else ''}; {tipo}",
        formula="N = p^a·q^b·…; quantidade de divisores = (a + 1)·(b + 1)·…",
        dados={"N": str(valor)},
        passos=passos,
        explicacao=(
            "Um número primo tem exatamente dois divisores: 1 e ele mesmo. Todo inteiro maior que 1 é um produto de primos. "
            "Dicas: ele é divisível por 2 se termina em algarismo par, por 3 se a soma dos algarismos é múltipla de 3 e por 5 se termina em 0 ou 5."
        ),
        valores={"fatores": {str(p): e for p, e in fatores.items()}, "quantidade": quantidade, "divisores": divisores, "primo": primo},
    )


def resolver_regra_de_tres(relacao: Literal["direta", "inversa"], a1: Numero, b1: Numero, a2: Numero) -> Resposta:
    """a1 está para b1, assim como a2 está para x."""
    exigir_positivos(**{"A inicial": a1, "B inicial": b1, "A final": a2})
    fa1, fb1, fa2 = fracao(a1), fracao(b1), fracao(a2)
    n = numero
    if relacao == "direta":
        x = fb1 * fa2 / fa1
        formula = "A₁ / A₂ = B₁ / x"
        conta = [
            f"{n(a1)} / {n(a2)} = {n(b1)} / x",
            f"Multiplicando em cruz: {n(a1)}·x = {n(b1)}·{n(a2)}",
            f"x = {n(b1)}·{n(a2)} / {n(a1)} = {exato(x)}",
        ]
        explicacao = "Nas grandezas diretamente proporcionais, quando uma dobra, a outra também dobra: a divisão entre elas não muda."
    else:
        x = fb1 * fa1 / fa2
        formula = "A₁·B₁ = A₂·x"
        conta = [f"{n(a1)}·{n(b1)} = {n(a2)}·x", f"x = {n(a1)}·{n(b1)} / {n(a2)} = {exato(x)}"]
        explicacao = "Nas grandezas inversamente proporcionais, quando uma dobra, a outra cai pela metade: o produto entre elas não muda."
    return Resposta(
        materia="matematica",
        titulo="Regra de três simples",
        resultado=f"x = {exato(x)}",
        formula=formula,
        dados={"A₁": n(a1), "B₁": n(b1), "A₂": n(a2)},
        passos=[f"As grandezas são {relacao}mente proporcionais: {formula}", *conta],
        explicacao=explicacao,
        valores={"x": para_float(x)},
    )


def resolver_regra_de_tres_composta(
    valor: Numero,
    diretas_antes: Lista | None = None,
    diretas_depois: Lista | None = None,
    inversas_antes: Lista | None = None,
    inversas_depois: Lista | None = None,
) -> Resposta:
    """valor é o da grandeza procurada na primeira situação."""
    da, dd, ia, id_ = (lista or [] for lista in (diretas_antes, diretas_depois, inversas_antes, inversas_depois))
    if len(da) != len(dd) or len(ia) != len(id_):
        raise ErroCalculo("Cada grandeza precisa de um valor antes e outro depois, na mesma ordem.")
    if not da and not ia:
        raise ErroCalculo("Informe ao menos uma grandeza, direta ou inversa.")
    if any(v < 1e-12 for v in (valor, *da, *dd, *ia, *id_)):
        raise ErroCalculo("Todos os valores devem ser maiores que zero.")
    cima, baixo = [*dd, *ia], [*da, *id_]
    x: Fraction = fracao(valor) * prod(map(fracao, cima)) / prod(map(fracao, baixo))
    vezes = "·".join
    n = numero
    return Resposta(
        materia="matematica",
        titulo="Regra de três composta",
        resultado=f"x = {exato(x)}",
        formula="x = valor·(diretas depois)·(inversas antes) / [(diretas antes)·(inversas depois)]",
        dados={
            "valor inicial": n(valor),
            **({"diretas": "; ".join(f"{n(a)} → {n(d)}" for a, d in zip(da, dd))} if da else {}),
            **({"inversas": "; ".join(f"{n(a)} → {n(d)}" for a, d in zip(ia, id_))} if ia else {}),
        },
        passos=[
            *(f"Direta, de {n(a)} para {n(d)}: multiplica por {n(d)}/{n(a)}" for a, d in zip(da, dd)),
            *(f"Inversa, de {n(a)} para {n(d)}: a fração inverte, multiplica por {n(a)}/{n(d)}" for a, d in zip(ia, id_)),
            f"x = {n(valor)}·{vezes(map(n, cima))} / ({vezes(map(n, baixo))}) = {exato(x)}",
        ],
        explicacao=(
            "Compare cada grandeza só com a procurada, imaginando as outras fixas. "
            "Se as duas aumentam juntas, é direta. Se uma aumenta e a outra diminui, é inversa e a fração é invertida."
        ),
        valores={"x": para_float(x)},
    )
