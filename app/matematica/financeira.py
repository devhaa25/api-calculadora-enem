"""Juros simples e compostos, e variações percentuais sucessivas."""

from fractions import Fraction
from math import expm1, isfinite, log, log1p
from typing import Literal

from app.comum.formato import dinheiro, numero, para_float
from app.comum.modelos import ErroCalculo, Resposta
from app.comum.validacao import exigir_positivos
from app.matematica.texto import fracao


def resolver_juros(
    regime: Literal["simples", "compostos"],
    capital: float | None = None,
    taxa: float | None = None,
    tempo: float | None = None,
    montante: float | None = None,
) -> Resposta:
    """A taxa é percentual, no mesmo período do tempo (ao mês e em meses, por exemplo)."""
    informados = {"C": capital, "i": taxa, "t": tempo, "M": montante}
    if list(informados.values()).count(None) != 1:
        raise ErroCalculo("Informe exatamente 3 dos 4 dados: capital, taxa, tempo e montante.")
    exigir_positivos(capital=capital, taxa=taxa, tempo=tempo, montante=montante)
    if capital is not None and montante is not None and montante <= capital:
        raise ErroCalculo("O montante deve ser maior que o capital.")

    def texto(nome: str, valor: float) -> str:
        return {"C": dinheiro, "M": dinheiro, "i": lambda v: f"{numero(v)}%", "t": numero}[nome](valor)

    simples = regime == "simples"
    dados = {k: texto(k, v) for k, v in informados.items() if v is not None}
    passos = ["M = C·(1 + i·t)" if simples else "M = C·(1 + i)^t"]
    try:
        if taxa is not None:
            i = taxa / 100
            passos.append(f"Taxa em decimal: i = {numero(taxa)} / 100 = {numero(i)}")
        if capital is None or montante is None:
            fator = 1 + i * tempo if simples else (1 + i) ** tempo
            conta = f"1 + {numero(i)}·{numero(tempo)}" if simples else f"(1 + {numero(i)})^{numero(tempo)}"
            passos.append(f"Fator de aumento: {conta} = {numero(fator)}")
            if montante is None:
                achado = montante = capital * fator
                falta, conta = "M", f"{dinheiro(capital)} × {numero(fator)}"
            else:
                achado = capital = montante / fator
                falta, conta = "C", f"{dinheiro(montante)} / {numero(fator)}"
        else:
            razao = montante / capital
            passos.append(f"M / C = {dinheiro(montante)} / {dinheiro(capital)} = {numero(razao)}")
            if tempo is None:
                falta = "t"
                achado = tempo = (razao - 1) / i if simples else log(razao) / log1p(i)
                conta = (
                    f"({numero(razao)} - 1) / {numero(i)}" if simples else f"log({numero(razao)}) / log(1 + {numero(i)})"
                )
            else:
                falta = "i"
                achado = taxa = 100 * ((razao - 1) / tempo if simples else expm1(log(razao) / tempo))
                conta = (
                    f"({numero(razao)} - 1) / {numero(tempo)}" if simples
                    else f"{numero(razao)}^(1/{numero(tempo)}) - 1"
                ) + f" = {numero(taxa / 100)}"
    except OverflowError:
        achado = float("inf")
    if not isfinite(achado):
        raise ErroCalculo("O resultado é grande demais para ser calculado. Use valores menores.")

    passos.append(f"{falta} = {conta} = {texto(falta, achado)}")
    juros = montante - capital
    passos.append(f"Juros: J = M - C = {dinheiro(montante)} - {dinheiro(capital)} = {dinheiro(juros)}")
    return Resposta(
        materia="matematica",
        titulo=f"Juros {regime}",
        resultado=f"{falta} = {texto(falta, achado)}; J = {dinheiro(juros)}",
        formula="J = C·i·t; M = C + J" if simples else "M = C·(1 + i)^t; J = M - C",
        dados=dados,
        passos=passos,
        explicacao=(
            "Nos juros simples, a taxa incide sempre sobre o capital inicial."
            if simples else "Nos juros compostos, a taxa incide sobre o valor já corrigido: são juros sobre juros."
        ) + " Taxa e tempo devem estar no mesmo período, como taxa ao mês e tempo em meses.",
        valores={"capital": capital, "taxa": taxa, "tempo": tempo, "montante": montante, "juros": juros},
    )


def resolver_variacoes(valor: float, variacoes: list[float]) -> Resposta:
    exigir_positivos(valor=valor)
    if not variacoes or any(v < -100 for v in variacoes):
        raise ErroCalculo("Informe ao menos uma variação. Um desconto não pode passar de 100%.")
    atual, acumulado = fracao(valor), Fraction(1)
    passos, etapas = [], [["Valor inicial", dinheiro(valor)]]
    for v in variacoes:
        fator = 1 + fracao(v) / 100
        novo = atual * fator
        nome = "Desconto" if v < 0 else "Aumento"
        passos.append(
            f"{nome} de {numero(abs(v))}%: {dinheiro(para_float(atual))} × {numero(para_float(fator))} = {dinheiro(para_float(novo))}"
        )
        atual, acumulado = novo, acumulado * fator
        etapas.append([f"{nome} de {numero(abs(v))}%", dinheiro(para_float(novo))])
    total = (acumulado - 1) * 100
    percentual = numero(para_float(abs(total)))
    variacao = "nenhuma" if total == 0 else f"{'aumento' if total > 0 else 'desconto'} de {percentual}%"
    passos.append(f"Fator acumulado = {numero(para_float(acumulado))}")
    passos.append(f"Variação total: ({numero(para_float(acumulado))} - 1)·100 = {numero(para_float(total))}%")
    return Resposta(
        materia="matematica",
        titulo="Variações percentuais sucessivas",
        resultado=f"Valor final = {dinheiro(para_float(atual))}; Variação total: {variacao}",
        formula="Valor final = valor inicial × (1 + i₁)·(1 + i₂)·…, com i negativo nos descontos",
        dados={"valor inicial": dinheiro(valor), "variações": "; ".join(f"{numero(v)}%" for v in variacoes)},
        passos=passos,
        explicacao="Cada porcentagem incide sobre o valor já alterado. Por isso, as porcentagens não podem ser simplesmente somadas.",
        valores={"final": para_float(atual), "variacao_total": para_float(total), "etapas": etapas},
    )
