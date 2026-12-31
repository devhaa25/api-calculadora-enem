"""MDC, MMC, divisores e regra de três."""

from fractions import Fraction
from math import gcd, lcm, prod
from typing import Annotated, Literal, TypedDict

from pydantic import Field

from app.comum.formato import exato, numero, para_float
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.matematica.texto import conferir_nome, fracao, potencia

# O limite de cada número é conferido na função, para a mensagem dizer ao aluno o que corrigir.
Inteiros = Annotated[list[Numero], Field(min_length=2, max_length=10)]
MAIOR_INTEIRO = 10**9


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


def _exigir_inteiro(n: float) -> int:
    if n != int(n) or not 1 <= n <= MAIOR_INTEIRO:
        raise ErroCalculo(f"Use números inteiros maiores que zero, de até 1 bilhão. Confira: {numero(n)}.")
    return int(n)


def resolver_mmc_mdc(numeros: Inteiros) -> Resposta:
    if len(numeros) < 2:
        raise ErroCalculo("Informe pelo menos dois números inteiros maiores que zero.")
    numeros = [_exigir_inteiro(n) for n in numeros]
    fatoracoes = [_fatorar(n) for n in numeros]
    primos = sorted(set().union(*fatoracoes))
    maiores = {p: max(f.get(p, 0) for f in fatoracoes) for p in primos}
    menores = {p: min(f.get(p, 0) for f in fatoracoes) for p in primos}
    mmc, mdc = lcm(*numeros), gcd(*numeros)
    return Resposta(
        materia="matematica",
        titulo="MDC e MMC",
        resultado=f"MDC = {mdc}; MMC = {mmc}",
        formula="MDC: só os primos comuns, com o menor expoente; MMC: todos os primos, com o maior expoente",
        dados={"números": "; ".join(map(str, numeros))},
        passos=[
            *(f"Fatorando: {n} = {_produto(f)}" for n, f in zip(numeros, fatoracoes)),
            f"MDC = {_produto(menores)} = {mdc}"
            + ("" if mdc > 1 else ". Não há fator primo comum a todos os números."),
            f"MMC = {_produto(maiores)} = {mmc}",
        ],
        explicacao=(
            "Use o MDC para repartir em partes iguais do maior tamanho possível, como cortar fitas sem sobra. "
            "Use o MMC para saber quando eventos que se repetem voltam a coincidir, como dois ônibus que saem juntos."
        ),
        valores={"mmc": mmc, "mdc": mdc, "fatoracoes": [{str(p): e for p, e in f.items()} for f in fatoracoes]},
    )


def resolver_divisores(numero_inteiro: Numero) -> Resposta:
    valor = _exigir_inteiro(numero_inteiro)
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
        resultado=f"{valor} = {_produto(fatores)}; {quantidade} divisor{'es' if quantidade > 1 else ''}; {valor} {tipo}",
        formula="N = p^a·q^b·…, em que p, q, … são primos; quantidade de divisores = (a + 1)·(b + 1)·…",
        dados={"N": str(valor)},
        passos=passos,
        explicacao=(
            "Um número primo tem exatamente dois divisores: 1 e ele mesmo. Todo inteiro maior que 1 é um produto de primos. "
            "Dicas: ele é divisível por 2 se termina em algarismo par, por 3 se a soma dos algarismos é múltipla de 3 e por 5 se termina em 0 ou 5."
        ),
        valores={"fatores": {str(p): e for p, e in fatores.items()}, "quantidade": quantidade, "divisores": divisores, "primo": primo},
    )


class Fracao(TypedDict):
    """Uma grandeza da proporção. O valor procurado fica nulo."""

    cima: Numero | None
    baixo: Numero | None


def resolver_regra_de_tres(
    tipo: Literal["simples", "composta"],
    fracoes: Annotated[list[Fracao], Field(min_length=2, max_length=3)],
    variavel: Annotated[str, Field(min_length=1, max_length=12, description="Nome da incógnita, como x")],
) -> Resposta:
    """Resolve A₁/A₂ = B₁/B₂ ou A₁/A₂ = (B₁/B₂)·(C₁/C₂), com a incógnita em qualquer lugar."""
    composta = tipo == "composta"
    if len(fracoes) != (3 if composta else 2):
        raise ErroCalculo("A regra de três simples tem 2 grandezas, e a composta tem 3.")
    conferir_nome(variavel)
    valores = [v for f in fracoes for v in (f["cima"], f["baixo"])]
    if valores.count(None) != 1:
        raise ErroCalculo("Preencha todos os valores, menos um: o que você procura.")
    if any(v is not None and v < 1e-12 for v in valores):
        raise ErroCalculo("Todos os valores devem ser maiores que zero.")

    def texto(v: Numero | None) -> str:
        return variavel if v is None else numero(v)

    def juntar(lado: Literal["cima", "baixo"]) -> tuple[Fraction, bool]:
        """Produto dos números de um lado das frações da direita e se a incógnita está entre eles."""
        numeros = [f[lado] for f in fracoes[1:]]
        return prod((fracao(v) for v in numeros if v is not None), start=Fraction(1)), None in numeros

    def produto(valor: Fraction, tem_variavel: bool, embaixo: bool = False) -> str:
        if not tem_variavel:
            return numero(valor)
        if not composta:
            return variavel
        return f"({numero(valor)}·{variavel})" if embaixo else f"{numero(valor)}·{variavel}"

    frac = [f"{texto(f['cima'])} / {texto(f['baixo'])}" for f in fracoes]
    passos = [f"Proporção: {frac[0]} = " + ("·".join(f"({f})" for f in frac[1:]) if composta else frac[1])]
    direita = {lado: juntar(lado) for lado in ("cima", "baixo")}
    if composta:
        passos.append(f"Multiplicando as frações: {frac[0]} = {produto(*direita['cima'])} / {produto(*direita['baixo'], embaixo=True)}")

    # Em cruz: (cima da esquerda)·(baixo da direita) = (baixo da esquerda)·(cima da direita).
    esquerda = {
        lado: (Fraction(1), True) if fracoes[0][lado] is None else (fracao(fracoes[0][lado]), False) for lado in ("cima", "baixo")
    }
    com_variavel, conhecidos = [esquerda["cima"], direita["baixo"]], [esquerda["baixo"], direita["cima"]]
    if not any(tem for _, tem in com_variavel):
        com_variavel, conhecidos = conhecidos, com_variavel
    # O fator 1 da própria incógnita não é escrito.
    fatores = [v for v, tem in com_variavel if not tem or v != 1]
    divisor = "·".join(map(numero, fatores))
    dividendo = "·".join(numero(v) for v, _ in conhecidos)
    x = prod(v for v, _ in conhecidos) / prod(v for v, _ in com_variavel)
    passos += [
        f"Multiplicando em cruz: {divisor}·{variavel} = {dividendo}",
        f"{variavel} = {dividendo} / " + (f"({divisor})" if len(fatores) > 1 else divisor) + f" = {exato(x)}",
    ]
    return Resposta(
        materia="matematica",
        titulo="Regra de três composta" if composta else "Regra de três simples",
        resultado=f"{variavel} = {exato(x)}",
        formula="A₁ / A₂ = (B₁ / B₂)·(C₁ / C₂)" if composta else "A₁ / A₂ = B₁ / B₂",
        dados={f"grandeza {i}": f"{texto(f['cima'])} e {texto(f['baixo'])}" for i, f in enumerate(fracoes, 1)},
        passos=passos,
        explicacao=(
            "Se o termo é diretamente proporcional ao que você quer, escreva os valores dele na mesma ordem da fração da variável. "
            "Se é inversamente proporcional, inverta a fração: troque o de cima com o de baixo."
        ),
        valores={"variavel": variavel, "valor": para_float(x)},
    )
