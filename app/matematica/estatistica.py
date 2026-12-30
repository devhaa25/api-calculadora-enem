"""Média, mediana, moda, variância e desvio padrão (populacionais)."""

from collections import Counter
from fractions import Fraction
from math import sqrt

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Resposta

ITENS_EXIBIDOS = 15


def _juntar(itens: list[str], separador: str) -> str:
    if len(itens) > ITENS_EXIBIDOS:
        itens = [*itens[: ITENS_EXIBIDOS - 1], "…", itens[-1]]
    return separador.join(itens)


def resolver(valores: list[float]) -> Resposta:
    if not valores:
        raise ErroCalculo("Informe pelo menos um valor.")
    # Frações exatas evitam erros como 0,1 + 0,2 = 0,30000000000000004.
    dados = sorted(Fraction(str(v)) for v in valores)
    n = len(dados)
    soma = sum(dados)
    media = soma / n

    meio = n // 2
    if n % 2:
        mediana = dados[meio]
        passo_mediana = f"n é ímpar: a mediana é o {meio + 1}º valor = {numero(mediana)}"
    else:
        mediana = (dados[meio - 1] + dados[meio]) / 2
        passo_mediana = (
            f"n é par: a mediana é a média do {meio}º e do {meio + 1}º valores = "
            f"({numero(dados[meio - 1])} + {par(dados[meio])}) / 2 = {numero(mediana)}"
        )

    contagem = Counter(dados)
    maximo = max(contagem.values())
    modas = [v for v, vezes in contagem.items() if vezes == maximo]
    if len(contagem) > 1 and len(modas) == len(contagem):
        modas = []
    texto_moda = _juntar([numero(m) for m in modas], " e ") if modas else "não há (amodal)"

    variancia = sum((v - media) ** 2 for v in dados) / n
    desvio = sqrt(variancia)
    return Resposta(
        materia="matematica",
        titulo="Estatística",
        resultado=(
            f"Média = {numero(media)}; mediana = {numero(mediana)}; moda: {texto_moda}; "
            f"desvio padrão = {numero(desvio)}"
        ),
        formula="média = Σx / n; variância = Σ(x - média)² / n; desvio padrão = √variância",
        dados={"valores": _juntar([numero(v) for v in valores], "; "), "n": str(n)},
        passos=[
            f"Média = ({_juntar([par(v) for v in dados], ' + ')}) / {n} = {numero(soma)} / {n} = {numero(media)}",
            f"Em ordem crescente: {_juntar([numero(v) for v in dados], '; ')}",
            passo_mediana,
            f"Moda (valor mais frequente): {texto_moda}" + (f", {maximo} vez(es)" if modas else ""),
            f"Variância = ({_juntar([f'({numero(v)} - {par(media)})²' for v in dados], ' + ')}) / {n} = {numero(variancia)}",
            f"Desvio padrão = √{numero(variancia)} = {numero(desvio)}",
        ],
        explicacao=(
            "O desvio padrão mostra o quanto os valores se afastam da média: quanto menor, mais regulares são os dados. "
            "O cálculo usa a fórmula populacional (divide por n), a mais comum no ensino médio."
        ),
        valores={
            "media": float(media), "mediana": float(mediana), "modas": [float(m) for m in modas],
            "variancia": float(variancia), "desvio_padrao": desvio,
        },
    )
