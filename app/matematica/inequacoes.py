"""Inequações do 1º e do 2º grau e equação modular."""

from typing import Literal

from app.comum.formato import exato, para_float
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.matematica.texto import fracao, par_exato, polinomio, raizes_segundo_grau

Sinal = Literal["maior", "maior_igual", "menor", "menor_igual"]
SIMBOLOS = {"maior": ">", "maior_igual": "≥", "menor": "<", "menor_igual": "≤"}
INVERTIDO = {">": "<", "≥": "≤", "<": ">", "≤": "≥"}


def resolver_primeiro_grau(a: Numero, b: Numero, sinal: Sinal) -> Resposta:
    if a == 0:
        raise ErroCalculo("O coeficiente 'a' não pode ser zero: não haveria incógnita.")
    fa, fb = fracao(a), fracao(b)
    s = SIMBOLOS[sinal]
    final = INVERTIDO[s] if a < 0 else s
    raiz = -fb / fa
    passos = [
        f"{polinomio([fa, fb])} {s} 0",
        f"Passando o termo sem x para o outro lado: {polinomio([fa, fracao(0)])} {s} {exato(-fb)}",
    ]
    if a < 0:
        passos.append(f"Dividindo por {par_exato(fa)}, que é negativo, o sinal {s} vira {final}")
    else:
        passos.append(f"Dividindo por {par_exato(fa)}, que é positivo, o sinal não muda")
    passos.append(f"x {final} {exato(raiz)}")
    return Resposta(
        materia="matematica",
        titulo="Inequação do 1º grau",
        resultado=f"x {final} {exato(raiz)}",
        formula=f"a·x + b {s} 0",
        dados={"a": exato(fa), "b": exato(fb), "sinal": s},
        passos=passos,
        explicacao=(
            "Resolve-se como uma equação, com um cuidado: ao multiplicar ou dividir por um número negativo, "
            "o sinal da desigualdade inverte. Por exemplo, 2 < 3, mas -2 > -3."
        ),
        valores={"limite": para_float(raiz), "sinal": final},
    )


def resolver_segundo_grau(a: Numero, b: Numero, c: Numero, sinal: Sinal) -> Resposta:
    if a == 0:
        raise ErroCalculo("O coeficiente 'a' não pode ser zero: a inequação seria do 1º grau.")
    fa, fb, fc = fracao(a), fracao(b), fracao(c)
    s = SIMBOLOS[sinal]
    com_zero = sinal.endswith("igual")
    quer_positivo = sinal.startswith("maior")
    sinal_de_a = quer_positivo == (a > 0)  # a parte procurada tem o mesmo sinal de a
    delta = fb**2 - 4 * fa * fc
    passos = [
        f"{polinomio([fa, fb, fc])} {s} 0",
        f"Δ = {par_exato(fb)}² - 4·{par_exato(fa)}·{par_exato(fc)} = {exato(delta)}",
    ]
    lado = "cima" if a > 0 else "baixo"
    raizes: list[float] = []
    if delta < 0:
        passos.append(f"Δ < 0: não há raízes, e a função tem sempre o sinal de a ({'positivo' if a > 0 else 'negativo'})")
        solucao = "todo x real" if sinal_de_a else "não há solução real"
    elif delta == 0:
        r = -fb / (2 * fa)
        raizes, t = [para_float(r)], exato(r)
        passos.append(f"Δ = 0: duas raízes iguais, x = {t}; fora delas, a função tem o sinal de a")
        if sinal_de_a:
            solucao = "todo x real" if com_zero else f"todo x real diferente de {t}"
        else:
            solucao = f"x = {t}" if com_zero else "não há solução real"
    else:
        (r1, t1), (r2, t2) = raizes_segundo_grau(fa, fb, delta)
        raizes = [r1, r2]
        menor = "≤" if com_zero else "<"
        maior = INVERTIDO[menor]
        passos.append(f"Raízes: {t1} e {t2}")
        if sinal_de_a:
            passos.append("Fora do intervalo das raízes a função tem o sinal de a, e é essa parte que interessa")
            solucao = f"x {menor} {t1} ou x {maior} {t2}"
        else:
            passos.append("Entre as raízes a função tem o sinal contrário ao de a, e é essa parte que interessa")
            solucao = f"{t1} {menor} x {menor} {t2}"
    passos.append(f"Solução: {solucao}")
    return Resposta(
        materia="matematica",
        titulo="Inequação do 2º grau",
        resultado=solucao[0].upper() + solucao[1:] if solucao[0] in "tn" else solucao,
        formula=f"a·x² + b·x + c {s} 0",
        dados={"a": exato(fa), "b": exato(fb), "c": exato(fc), "sinal": s},
        passos=passos,
        explicacao=(
            f"A parábola tem concavidade para {lado}. O sinal > 0 pede a parte do gráfico acima do eixo x, "
            "e o sinal < 0 pede a parte abaixo. Com ≥ ou ≤, as raízes também entram na solução."
        ),
        valores={"delta": para_float(delta), "raizes": raizes, "solucao": solucao},
    )


def resolver_modular(a: Numero, b: Numero, c: Numero) -> Resposta:
    """Resolve |a·x + b| = c."""
    if a == 0:
        raise ErroCalculo("O coeficiente 'a' não pode ser zero: não haveria incógnita.")
    fa, fb, fc = fracao(a), fracao(b), fracao(c)
    dentro = polinomio([fa, fb])
    passos = [f"|{dentro}| = {exato(fc)}"]
    if c < 0:
        solucoes = []
        resultado = "Não há solução real"
        passos.append("Um módulo nunca é negativo, então a igualdade é impossível")
    else:
        solucoes = [(fc - fb) / fa] if c == 0 else [(fc - fb) / fa, (-fc - fb) / fa]
        for lado, x in zip((fc, -fc), solucoes):
            passos.append(f"{dentro} = {exato(lado)}, então x = {exato(x)}")
        textos = [exato(x) for x in solucoes]
        resultado = f"x = {textos[0]}" if c == 0 else f"x₁ = {textos[0]}; x₂ = {textos[1]}"
    return Resposta(
        materia="matematica",
        titulo="Equação modular",
        resultado=resultado,
        formula="|a·x + b| = c, então a·x + b = c ou a·x + b = -c",
        dados={"a": exato(fa), "b": exato(fb), "c": exato(fc)},
        passos=passos,
        explicacao=(
            "O módulo é uma distância, e uma distância nunca é negativa." if c < 0
            else "Só o zero tem módulo igual a zero, por isso há um caso só." if c == 0
            else "Dois números opostos estão à mesma distância do zero, por isso há dois casos."
        ),
        valores={"solucoes": [para_float(x) for x in solucoes]},
    )
