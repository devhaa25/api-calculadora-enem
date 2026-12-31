"""Balanceamento de equações químicas pelo método algébrico."""

import re
from dataclasses import dataclass
from fractions import Fraction
from math import gcd, lcm

from app.comum.modelos import ErroCalculo, Resposta
from app.quimica.formula import contar_atomos, normalizar

MAX_SUBSTANCIAS = 12


class EquacaoAmbigua(ErroCalculo):
    """Há mais de um balanceamento possível só pela contagem de átomos."""


@dataclass
class Equacao:
    reagentes: list[str]
    produtos: list[str]
    coeficientes: dict[str, int]
    atomos: dict[str, dict[str, int]]

    def __str__(self) -> str:
        def lado(substancias: list[str]) -> str:
            return " + ".join(
                (f"{self.coeficientes[s]} " if self.coeficientes[s] > 1 else "") + s for s in substancias
            )

        return f"{lado(self.reagentes)} → {lado(self.produtos)}"


def _ler_lados(texto: str) -> tuple[list[str], list[str]]:
    lados = re.split(r"<=>|<->|⇌|->|→|=", texto)
    if len(lados) != 2:
        raise ErroCalculo("Escreva a equação com uma seta, como em H2 + O2 -> H2O.")
    # Coeficientes já escritos são descartados: o balanceamento os recalcula.
    reagentes, produtos = ([re.sub(r"^[0-9]+", "", normalizar(s)) for s in lado.split("+")] for lado in lados)
    todas = reagentes + produtos
    if not all(todas):
        raise ErroCalculo("Há uma substância vazia na equação. Confira os sinais de + e a seta.")
    if len(set(todas)) != len(todas):
        raise ErroCalculo("Cada substância deve aparecer uma só vez na equação.")
    if len(todas) > MAX_SUBSTANCIAS:
        raise ErroCalculo(f"O limite é de {MAX_SUBSTANCIAS} substâncias por equação.")
    return reagentes, produtos


def _resolver_sistema(matriz: list[list[Fraction]]) -> list[int]:
    """Menor solução inteira do sistema homogêneo, por escalonamento."""
    colunas = len(matriz[0])
    pivos: list[int] = []
    for col in range(colunas):
        lin = len(pivos)
        escolhida = next((i for i in range(lin, len(matriz)) if matriz[i][col]), None)
        if escolhida is None:
            continue
        matriz[lin], matriz[escolhida] = matriz[escolhida], matriz[lin]
        pivo = matriz[lin][col]
        matriz[lin] = [v / pivo for v in matriz[lin]]
        for i, linha in enumerate(matriz):
            if i != lin and linha[col]:
                fator = linha[col]
                matriz[i] = [v - fator * p for v, p in zip(linha, matriz[lin])]
        pivos.append(col)

    livres = [c for c in range(colunas) if c not in pivos]
    if not livres:
        raise ErroCalculo("Não é possível balancear essa equação. Confira as fórmulas.")
    if len(livres) > 1:
        raise EquacaoAmbigua("Essa equação admite mais de um balanceamento. Separe-a em reações mais simples.")
    solucao = [Fraction(0)] * colunas
    solucao[livres[0]] = Fraction(1)
    for lin, col in enumerate(pivos):
        solucao[col] = -matriz[lin][livres[0]]
    if any(v <= 0 for v in solucao):
        raise ErroCalculo("Não é possível balancear essa equação. Confira as fórmulas e os lados da seta.")
    mmc = lcm(*(v.denominator for v in solucao))
    inteiros = [int(v * mmc) for v in solucao]
    divisor = gcd(*inteiros)
    return [v // divisor for v in inteiros]


def balancear(texto: str) -> Equacao:
    reagentes, produtos = _ler_lados(texto)
    substancias = reagentes + produtos
    atomos = {s: contar_atomos(s) for s in substancias}
    antes, depois = ({e for s in lado for e in atomos[s]} for lado in (reagentes, produtos))
    if antes != depois:
        faltam = ", ".join(sorted(antes ^ depois))
        raise ErroCalculo(f"Estes elementos aparecem em só um lado da equação: {faltam}.")
    matriz = [
        [Fraction(atomos[s].get(e, 0) * (1 if s in reagentes else -1)) for s in substancias] for e in sorted(antes)
    ]
    try:
        coeficientes = _resolver_sistema([linha[:] for linha in matriz])
    except EquacaoAmbigua:
        if "H2O2" not in reagentes or "O2" not in produtos:
            raise
        # Quando a água oxigenada é oxidada, todo o O2 vem dela: 1 H2O2 para 1 O2.
        matriz.append([Fraction({"H2O2": 1, "O2": -1}.get(s, 0)) for s in substancias])
        coeficientes = _resolver_sistema(matriz)
    return Equacao(reagentes, produtos, dict(zip(substancias, coeficientes)), atomos)


def resolver(texto: str) -> Resposta:
    eq = balancear(texto)
    substancias = eq.reagentes + eq.produtos
    letras = dict(zip(substancias, "abcdefghijkl"))
    elementos = list(dict.fromkeys(e for s in eq.reagentes for e in eq.atomos[s]))

    def lado(elemento: str, lista: list[str]) -> str:
        termos = ((eq.atomos[s].get(elemento, 0), letras[s]) for s in lista)
        return " + ".join(f"{n if n > 1 else ''}{letra}" for n, letra in termos if n)

    def incognitas(lista: list[str]) -> str:
        return " + ".join(f"{letras[s]} {s}" for s in lista)

    totais = {e: sum(eq.coeficientes[s] * eq.atomos[s].get(e, 0) for s in eq.reagentes) for e in elementos}
    return Resposta(
        materia="quimica",
        titulo="Balanceamento de equação",
        resultado=str(eq),
        formula="Átomos de cada elemento nos reagentes = átomos nos produtos",
        dados={"equação": texto.strip()},
        passos=[
            f"Um coeficiente desconhecido por substância: {incognitas(eq.reagentes)} → {incognitas(eq.produtos)}",
            *(f"{e}: {lado(e, eq.reagentes)} = {lado(e, eq.produtos)}" for e in elementos),
            "Menores inteiros que resolvem o sistema: "
            + ", ".join(f"{letras[s]} = {eq.coeficientes[s]}" for s in substancias),
            "Conferindo os átomos em cada lado: " + ", ".join(f"{e} = {n}" for e, n in totais.items()),
        ],
        explicacao="Pela lei de Lavoisier, os átomos não são criados nem destruídos: só os coeficientes mudam, nunca os índices das fórmulas.",
        valores={"reagentes": eq.reagentes, "produtos": eq.produtos, "coeficientes": eq.coeficientes},
    )
