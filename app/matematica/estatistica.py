"""Média, mediana, moda, variância e desvio padrão (populacionais)."""

from collections import Counter
from fractions import Fraction
from math import sqrt
from typing import Annotated

from pydantic import Field

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Lista, Numero, Resposta
from app.matematica.texto import fracao

ITENS_EXIBIDOS = 15
Frequencias = Annotated[list[Annotated[int, Field(ge=0, le=10**6)]], Field(min_length=1, max_length=20)]


def _juntar(itens: list[str], separador: str) -> str:
    if len(itens) > ITENS_EXIBIDOS:
        itens = [*itens[: ITENS_EXIBIDOS - 1], "…", itens[-1]]
    return separador.join(itens)


def _resolver_lista(valores: list[float]) -> Resposta:
    if not valores:
        raise ErroCalculo("Informe pelo menos um valor.")
    # Frações exatas evitam erros como 0,1 + 0,2 = 0,30000000000000004.
    dados = sorted(fracao(v) for v in valores)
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


def resolver_ponderada(valores: Lista, pesos: Lista) -> Resposta:
    if len(valores) != len(pesos):
        raise ErroCalculo("Informe um peso para cada valor, na mesma ordem.")
    if any(p < 0 for p in pesos) or not any(pesos):
        raise ErroCalculo("Os pesos não podem ser negativos, e pelo menos um deve ser maior que zero.")
    v, p = ([fracao(x) for x in lista] for lista in (valores, pesos))
    soma, total = sum(x * y for x, y in zip(v, p)), sum(p)
    media = soma / total
    return Resposta(
        materia="matematica",
        titulo="Média ponderada",
        resultado=f"Média = {numero(media)}",
        formula="média = (x₁·p₁ + x₂·p₂ + … + xₙ·pₙ) / (p₁ + p₂ + … + pₙ)",
        dados={"valores": "; ".join(map(numero, valores)), "pesos": "; ".join(map(numero, pesos))},
        passos=[
            f"Cada valor vezes o seu peso: {_juntar([f'{par(x)}·{numero(y)}' for x, y in zip(v, p)], ' + ')} = {numero(soma)}",
            f"Soma dos pesos: {_juntar([numero(y) for y in p], ' + ')} = {numero(total)}",
            f"Média = {numero(soma)} / {numero(total)} = {numero(media)}",
        ],
        explicacao="O peso diz quantas vezes cada valor conta. Com todos os pesos iguais, o resultado é a média comum.",
        valores={"media": float(media)},
    )


def resolver_tabela(valores: Lista, frequencias: Frequencias) -> Resposta:
    """Dados agrupados sem intervalos: cada valor e quantas vezes ele aparece."""
    if len(valores) != len(frequencias):
        raise ErroCalculo("Informe uma frequência para cada valor, na mesma ordem.")
    if len(set(valores)) != len(valores):
        raise ErroCalculo("Há um valor repetido. Escreva cada valor uma vez e some as frequências dele.")
    if not any(frequencias):
        raise ErroCalculo("Pelo menos uma frequência deve ser maior que zero.")
    linhas = sorted((fracao(v), f) for v, f in zip(valores, frequencias) if f)
    n = sum(f for _, f in linhas)
    soma = sum(v * f for v, f in linhas)
    media = soma / n

    def na_posicao(posicao: int) -> Fraction:
        acumulada = 0
        for v, f in linhas:
            acumulada += f
            if acumulada >= posicao:
                return v
        raise AssertionError

    acumuladas = [sum(f for _, f in linhas[: i + 1]) for i in range(len(linhas))]
    if n % 2:
        mediana = na_posicao(n // 2 + 1)
        passo_mediana = f"n é ímpar: a mediana é o {n // 2 + 1}º valor = {numero(mediana)}"
    else:
        antes, depois = na_posicao(n // 2), na_posicao(n // 2 + 1)
        mediana = (antes + depois) / 2
        passo_mediana = (
            f"n é par: a mediana é a média do {n // 2}º e do {n // 2 + 1}º valores = "
            f"({numero(antes)} + {par(depois)}) / 2 = {numero(mediana)}"
        )
    maior = max(f for _, f in linhas)
    modas = [v for v, f in linhas if f == maior]
    if len(linhas) > 1 and len(modas) == len(linhas):
        modas = []
    texto_moda = " e ".join(map(numero, modas)) if modas else "não há (amodal)"
    variancia = sum(f * (v - media) ** 2 for v, f in linhas) / n
    desvio = sqrt(variancia)
    return Resposta(
        materia="matematica",
        titulo="Tabela de frequências",
        resultado=(
            f"Média = {numero(media)}; mediana = {numero(mediana)}; moda: {texto_moda}; desvio padrão = {numero(desvio)}"
        ),
        formula="média = Σ(x·f) / Σf; variância = Σ[f·(x - média)²] / Σf",
        dados={"valores": "; ".join(map(numero, valores)), "frequências": "; ".join(map(str, frequencias))},
        passos=[
            f"Total de dados: n = {_juntar([str(f) for _, f in linhas], ' + ')} = {n}",
            f"Média = ({_juntar([f'{par(v)}·{f}' for v, f in linhas], ' + ')}) / {n} = {numero(soma)} / {n} = {numero(media)}",
            "Frequência acumulada: " + _juntar([f"até {numero(v)}, {a}" for (v, _), a in zip(linhas, acumuladas)], "; "),
            passo_mediana,
            f"Moda (maior frequência, {maior}): {texto_moda}",
            f"Variância = ({_juntar([f'{f}·({numero(v)} - {par(media)})²' for v, f in linhas], ' + ')}) / {n} = {numero(variancia)}",
            f"Desvio padrão = √{numero(variancia)} = {numero(desvio)}",
        ],
        explicacao=(
            "A frequência diz quantas vezes o valor aparece. A moda é o valor de maior frequência, e não a própria frequência. "
            "Para a mediana, use a frequência acumulada para descobrir em que linha está a posição do meio."
        ),
        valores={
            "n": n, "media": float(media), "mediana": float(mediana), "modas": [float(m) for m in modas],
            "variancia": float(variancia), "desvio_padrao": desvio,
        },
    )


def resolver(
    valores: Annotated[list[Numero], Field(min_length=1, max_length=1000)],
    frequencias: Annotated[list[Numero], Field(max_length=1000)] | None = None,
) -> Resposta:
    """Sem frequências, cada valor conta uma vez. Com frequências decimais, elas são pesos, e só a média faz sentido."""
    if frequencias is None:
        r = _resolver_lista(valores)
        tabela = Counter(valores)
    else:
        if len(frequencias) != len(valores):
            raise ErroCalculo("Informe uma frequência para cada valor, na mesma ordem.")
        if any(f < 0 for f in frequencias) or not any(frequencias):
            raise ErroCalculo("As frequências não podem ser negativas, e pelo menos uma deve ser maior que zero.")
        # Um valor repetido em duas linhas soma as frequências das duas.
        tabela = Counter()
        for v, f in zip(valores, frequencias):
            tabela[v] += f
        if any(f != int(f) for f in frequencias):
            r = resolver_ponderada(valores, frequencias)
            r.explicacao = "Com números decimais na segunda coluna, eles são pesos: dizem quanto cada valor conta. Nesse caso, só a média é calculada."
            r.valores["linhas"] = sorted([v, f] for v, f in tabela.items() if f)
            return r
        r = resolver_tabela(list(tabela), [int(f) for f in tabela.values()])
    linhas = sorted([v, int(f)] for v, f in tabela.items() if f)
    menor, maior, n = linhas[0][0], linhas[-1][0], sum(f for _, f in linhas)
    amplitude = fracao(maior) - fracao(menor)
    modas = r.valores["modas"]
    moda = _juntar([numero(m) for m in modas], " e ") if modas else "não há"
    r.titulo = "Estatística"
    r.resultado = "; ".join([
        f"Média = {numero(r.valores['media'])}", f"Mediana = {numero(r.valores['mediana'])}", f"Moda: {moda}",
        f"Desvio padrão = {numero(r.valores['desvio_padrao'])}", f"Variância = {numero(r.valores['variancia'])}",
        f"Amplitude = {numero(amplitude)}", f"Quantidade de dados: n = {n}",
    ])
    r.passos.append(f"Amplitude = maior - menor = {numero(maior)} - {par(menor)} = {numero(amplitude)}")
    r.valores |= {"n": n, "amplitude": float(amplitude), "linhas": linhas}
    return r
