"""Operações com matrizes, determinante, inversa e sistemas lineares."""

from fractions import Fraction
from typing import Literal

from app.comum.formato import exato, para_float
from app.comum.modelos import ErroCalculo, Resposta
from app.matematica.texto import fracao

Matriz = list[list[Fraction]]


def _ler(linhas: list[list[float]], nome: str = "matriz") -> Matriz:
    if not linhas or not linhas[0] or len({len(linha) for linha in linhas}) != 1:
        raise ErroCalculo(f"Todas as linhas da {nome} devem ter a mesma quantidade de números.")
    return [[fracao(v) for v in linha] for linha in linhas]


def _par(x: Fraction) -> str:
    return f"({exato(x)})" if x < 0 else exato(x)


def _texto(m: Matriz) -> str:
    return "[" + "; ".join(" ".join(exato(v) for v in linha) for linha in m) + "]"


def _para_tabela(m: Matriz) -> list[list[str]]:
    return [[exato(v) for v in linha] for linha in m]


def _menor(m: Matriz, i: int, j: int) -> Matriz:
    return [linha[:j] + linha[j + 1 :] for k, linha in enumerate(m) if k != i]


def _det(m: Matriz) -> Fraction:
    if not m:
        return Fraction(1)
    return sum(((-1) ** j * v * _det(_menor(m, 0, j)) for j, v in enumerate(m[0])), Fraction(0))


def _passos_det(m: Matriz, nome: str = "det") -> list[str]:
    n = len(m)
    if n == 1:
        return [f"{nome} = {exato(m[0][0])}"]
    if n == 2:
        (a, b), (c, d) = m
        return [f"{nome} = {_par(a)}·{_par(d)} - {_par(b)}·{_par(c)} = {exato(_det(m))}"]
    descem = [[m[i][(j + i) % 3] for i in range(3)] for j in range(3)]
    sobem = [[m[i][(j - i) % 3] for i in range(3)] for j in range(3)]

    def soma(diagonais: Matriz) -> tuple[str, Fraction]:
        total = sum(d[0] * d[1] * d[2] for d in diagonais)
        return " + ".join("·".join(map(_par, d)) for d in diagonais), total

    (t1, s1), (t2, s2) = soma(descem), soma(sobem)
    return [
        f"{nome}, regra de Sarrus, diagonais principais: {t1} = {exato(s1)}",
        f"{nome}, diagonais secundárias: {t2} = {exato(s2)}",
        f"{nome} = {exato(s1)} - {_par(s2)} = {exato(s1 - s2)}",
    ]


def _passos_inversa(m: Matriz, det: Fraction, inversa: Matriz) -> list[str]:
    n = len(m)
    if n == 1:
        return [f"Como det ≠ 0, a inversa existe: A⁻¹ = 1 / det = 1 / {_par(det)} = {exato(1 / det)}"]
    fim = f"Dividindo cada número por det, que é {exato(det)}: A⁻¹ = {_texto(inversa)}"
    if n == 2:
        (a, b), (c, d) = m
        return [
            "Como det ≠ 0, a inversa existe",
            f"Na ordem 2, troque de lugar os números da diagonal principal e mude o sinal dos outros dois: {_texto([[d, -b], [-c, a]])}",
            fim,
        ]
    passos = ["Como det ≠ 0, a inversa existe. Cada cofator é o determinante do que sobra sem a linha e a coluna do número, com o sinal + ou - alternado"]
    cofatores = []
    for i in range(n):
        linha, contas = [], []
        for j in range(n):
            (a, b), (c, d) = _menor(m, i, j)
            sinal = -1 if (i + j) % 2 else 1
            linha.append(sinal * (a * d - b * c))
            contas.append(f"C{'₁₂₃'[i]}{'₁₂₃'[j]} = {'-' if sinal < 0 else ''}({_par(a)}·{_par(d)} - {_par(b)}·{_par(c)}) = {exato(linha[-1])}")
        cofatores.append(linha)
        passos.append(f"Cofatores da linha {i + 1}: {'; '.join(contas)}")
    return [*passos, f"Transposta dos cofatores, em que as linhas viram colunas: {_texto([list(c) for c in zip(*cofatores)])}", fim]


def resolver_determinante(matriz: list[list[float]]) -> Resposta:
    m = _ler(matriz)
    n = len(m)
    if n != len(m[0]) or n > 3:
        raise ErroCalculo("O determinante é calculado para matrizes quadradas de ordem 1, 2 ou 3.")
    det = _det(m)
    passos = _passos_det(m)
    valores: dict = {"determinante": para_float(det)}
    if det:
        inversa = [[(-1) ** (i + j) * _det(_menor(m, j, i)) / det for j in range(n)] for i in range(n)]
        passos += _passos_inversa(m, det, inversa)
        valores |= {"matriz": _para_tabela(inversa), "nome_matriz": "A⁻¹"}
        explicacao = "O determinante é diferente de zero, então a matriz tem inversa."
    else:
        explicacao = "O determinante é zero, então a matriz não tem inversa."
    return Resposta(
        materia="matematica", titulo="Determinante e inversa", resultado=f"det A = {exato(det)}" + ("" if det else "; A matriz não tem inversa"),
        formula="Ordem 2: det = a·d - b·c; Ordem 3: regra de Sarrus",
        dados={"matriz": _texto(m)}, passos=passos, explicacao=explicacao, valores=valores,
    )


def resolver_operacao(
    operacao: Literal["soma", "subtracao", "multiplicacao"], a: list[list[float]], b: list[list[float]]
) -> Resposta:
    ma, mb = _ler(a, "matriz A"), _ler(b, "matriz B")
    ordem_a, ordem_b = (len(ma), len(ma[0])), (len(mb), len(mb[0]))
    passos = [f"A é {ordem_a[0]}×{ordem_a[1]} e B é {ordem_b[0]}×{ordem_b[1]}"]
    if operacao == "multiplicacao":
        if ordem_a[1] != ordem_b[0]:
            raise ErroCalculo("Para multiplicar, o número de colunas de A deve ser igual ao número de linhas de B.")
        colunas = list(zip(*mb))
        r = [[sum(x * y for x, y in zip(linha, col)) for col in colunas] for linha in ma]
        for i, linha in enumerate(ma):
            for j, col in enumerate(colunas):
                conta = " + ".join(f"{_par(x)}·{_par(y)}" for x, y in zip(linha, col))
                passos.append(f"Linha {i + 1} de A × coluna {j + 1} de B: {conta} = {exato(r[i][j])}")
        titulo, formula = "Multiplicação de matrizes", "Cada elemento é a soma dos produtos da linha de A pela coluna de B"
        explicacao = "A ordem importa: em geral, A·B é diferente de B·A."
    else:
        if ordem_a != ordem_b:
            raise ErroCalculo("Para somar ou subtrair, as duas matrizes devem ter o mesmo tamanho.")
        s, op = (1, "+") if operacao == "soma" else (-1, "-")
        r = [[x + s * y for x, y in zip(la, lb)] for la, lb in zip(ma, mb)]
        for i, (la, lb) in enumerate(zip(ma, mb)):
            contas = "; ".join(f"{exato(x)} {op} {_par(y)} = {exato(x + s * y)}" for x, y in zip(la, lb))
            passos.append(f"Linha {i + 1}: {contas}")
        titulo = "Soma de matrizes" if s == 1 else "Subtração de matrizes"
        formula, explicacao = f"cᵢⱼ = aᵢⱼ {op} bᵢⱼ", "Opera-se cada elemento com o que está na mesma posição da outra matriz."
    nome = {"soma": "A + B", "subtracao": "A - B", "multiplicacao": "A × B"}[operacao]
    return Resposta(
        materia="matematica", titulo=titulo, resultado=f"{nome} = {_texto(r)}", formula=formula,
        dados={"A": _texto(ma), "B": _texto(mb)}, passos=passos, explicacao=explicacao,
        valores={"matriz": _para_tabela(r), "nome_matriz": nome},
    )


def _posto(m: Matriz) -> int:
    m, posto = [linha[:] for linha in m], 0
    for col in range(len(m[0])):
        pivo = next((i for i in range(posto, len(m)) if m[i][col]), None)
        if pivo is None:
            continue
        m[posto], m[pivo] = m[pivo], m[posto]
        for i in range(posto + 1, len(m)):
            fator = m[i][col] / m[posto][col]
            m[i] = [x - fator * y for x, y in zip(m[i], m[posto])]
        posto += 1
    return posto


def resolver_sistema(coeficientes: list[list[float]], termos: list[float]) -> Resposta:
    a = _ler(coeficientes, "matriz de coeficientes")
    b = [fracao(t) for t in termos]
    n = len(a)
    if n not in (2, 3) or len(a[0]) != n or len(b) != n:
        raise ErroCalculo("Use 2 equações com 2 incógnitas ou 3 equações com 3 incógnitas, e um termo independente por equação.")
    letras = "xyz"[:n]
    det = _det(a)
    passos = _passos_det(a, "D")
    valores: dict = {"determinante": para_float(det)}
    if det:
        solucao = {}
        for j, letra in enumerate(letras):
            trocada = [linha[:j] + [b[i]] + linha[j + 1 :] for i, linha in enumerate(a)]
            dj = _det(trocada)
            solucao[letra] = dj / det
            passos += _passos_det(trocada, f"D{letra}")
            passos.append(f"{letra} = D{letra} / D = {exato(dj)} / {_par(det)} = {exato(solucao[letra])}")
        resultado = "; ".join(f"{k} = {exato(v)}" for k, v in solucao.items())
        classe = "possível e determinado (SPD): tem uma única solução"
        valores["solucao"] = {k: para_float(v) for k, v in solucao.items()}
    elif _posto(a) == _posto([linha + [t] for linha, t in zip(a, b)]):
        resultado, classe = "Infinitas soluções", "possível e indeterminado (SPI): tem infinitas soluções"
        passos.append("Como D = 0 e as equações não se contradizem, sobra ao menos uma incógnita livre.")
    else:
        resultado, classe = "Não há solução", "impossível (SI): não tem solução"
        passos.append("Como D = 0 e as equações se contradizem, nenhum valor atende a todas.")

    def equacao(linha: list[Fraction], termo: Fraction) -> str:
        return " + ".join(f"{_par(c)}{letra}" for c, letra in zip(linha, letras)) + f" = {exato(termo)}"

    return Resposta(
        materia="matematica", titulo="Sistema linear", resultado=resultado,
        formula="Regra de Cramer: x = Dx / D; y = Dy / D; z = Dz / D" if n == 3 else "Regra de Cramer: x = Dx / D; y = Dy / D",
        dados={f"equação {i}": equacao(linha, t) for i, (linha, t) in enumerate(zip(a, b), 1)},
        passos=passos,
        explicacao=f"O sistema é {classe}. D é o determinante dos coeficientes; em Dx, a coluna de x é trocada pelos termos independentes.",
        valores=valores,
    )
