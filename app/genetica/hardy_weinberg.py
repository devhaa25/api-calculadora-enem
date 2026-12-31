"""Equilíbrio de Hardy-Weinberg para um gene com dois alelos."""

from math import sqrt

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Resposta


def resolver(
    p: float | None = None,
    q: float | None = None,
    recessivos: float | None = None,
    dominantes: float | None = None,
    populacao: int | None = None,
) -> Resposta:
    informados = {"p": p, "q": q, "aa": recessivos, "A_": dominantes}
    dados = {k: v for k, v in informados.items() if v is not None}
    if len(dados) != 1:
        raise ErroCalculo("Informe exatamente 1 dado: p, q, recessivos ou dominantes.")
    nome, valor = next(iter(dados.items()))
    if not 0 <= valor <= 1:
        raise ErroCalculo("As frequências vão de 0 a 1. Para porcentagens, divida por 100: 4% = 0,04.")

    passos = []
    if nome == "p":
        q = 1 - p
        passos.append(f"p + q = 1, então q = 1 - {numero(p)} = {numero(q)}")
    else:
        if nome == "A_":
            recessivos = 1 - dominantes
            passos.append(f"Indivíduos aa: q² = 1 - {numero(dominantes)} = {numero(recessivos)}")
        if nome != "q":
            q = sqrt(recessivos)
            passos.append(f"aa = q², então q = √{numero(recessivos)} = {numero(q)}")
        p = 1 - q
        passos.append(f"p + q = 1, então p = 1 - {numero(q)} = {numero(p)}")

    frequencias = {"AA": p**2, "Aa": 2 * p * q, "aa": q**2}
    passos += [
        f"AA = p² = {numero(p)}² = {numero(frequencias['AA'])}",
        f"Aa = 2·p·q = 2·{numero(p)}·{numero(q)} = {numero(frequencias['Aa'])}",
        f"aa = q² = {numero(q)}² = {numero(frequencias['aa'])}",
    ]
    textos = {nome: numero(valor)}
    valores = {"p": p, "q": q, "genotipos": frequencias}
    if populacao is not None:
        esperados = {g: f * populacao for g, f in frequencias.items()}
        textos["população"] = str(populacao)
        passos.append(
            f"Em {populacao} indivíduos: " + ", ".join(f"{g} ≈ {round(n)}" for g, n in esperados.items())
        )
        valores["esperados"] = esperados
    return Resposta(
        materia="genetica",
        titulo="Equilíbrio de Hardy-Weinberg",
        resultado=f"p = {numero(p)}; q = {numero(q)}; "
        + "; ".join(f"{g} = {numero(f)}" + (f" (cerca de {round(valores['esperados'][g])} em {populacao})" if populacao else "") for g, f in frequencias.items()),
        formula="p + q = 1; p² + 2·p·q + q² = 1",
        dados=textos,
        passos=passos,
        explicacao=(
            "p é a frequência do alelo dominante (A) e q, a do recessivo (a). O equilíbrio supõe população grande, "
            "cruzamentos ao acaso e ausência de mutação, seleção natural e migração. "
            "Parte-se dos indivíduos aa porque só eles têm o genótipo revelado pelo fenótipo."
        ),
        valores=valores,
    )
