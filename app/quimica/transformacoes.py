"""Termoquímica, cinética, equilíbrio, pilhas, meia-vida e mistura de soluções."""

from fractions import Fraction
from math import isfinite, log2

from app.comum.formato import numero, par, para_float
from app.comum.modelos import ErroCalculo, Lista, Numero, Resposta, Texto
from app.comum.validacao import exigir_positivos
from app.quimica.balanceamento import Equacao, balancear
from app.quimica.entalpia import classificar

n = numero


def _associar(eq: Equacao, valores: list[float], nome: str) -> dict[str, float]:
    substancias = eq.reagentes + eq.produtos
    if len(valores) != len(substancias):
        raise ErroCalculo(f"Informe {len(substancias)} valores de {nome}, na ordem da equação: {', '.join(substancias)}.")
    return dict(zip(substancias, valores))


def _finito(x: float) -> float:
    if not isfinite(x) or x == 0:
        raise ErroCalculo("O resultado é grande ou pequeno demais para ser calculado. Confira os valores.")
    return x


def resolver_termoquimica(equacao: Texto, entalpias: Lista) -> Resposta:
    eq = balancear(equacao)
    h = _associar(eq, entalpias, "entalpia")

    def lado(lista: list[str]) -> tuple[str, Fraction]:
        conta = " + ".join(f"{eq.coeficientes[s]}·{par(h[s])}" for s in lista)
        return conta, sum((eq.coeficientes[s] * Fraction(str(h[s])) for s in lista), Fraction(0))

    (c1, hr), (c2, hp) = lado(eq.reagentes), lado(eq.produtos)
    dh = para_float(hp - hr)
    tipo = "exotérmica: libera calor" if dh < 0 else "endotérmica: absorve calor" if dh > 0 else "sem troca de calor"
    return Resposta(
        materia="quimica", titulo="Variação de entalpia", resultado=f"ΔH = {n(dh)} kJ; {classificar(dh)}",
        formula="ΔH = ΣH(produtos) - ΣH(reagentes)",
        dados={"equação": str(eq), **{f"H({s})": f"{n(v)} kJ/mol" for s, v in h.items()}},
        passos=[
            f"Equação balanceada: {eq}",
            f"Reagentes: {c1} = {n(hr)} kJ",
            f"Produtos: {c2} = {n(hp)} kJ",
            f"ΔH = {n(hp)} - {par(hr)} = {n(dh)} kJ",
        ],
        explicacao=f"A reação é {tipo}. O valor é para as quantidades em mol da equação balanceada. Substâncias simples no estado mais estável, como O2 e H2, têm entalpia de formação zero.",
        valores={"delta_h": dh, "reagentes": para_float(hr), "produtos": para_float(hp), "coeficientes": eq.coeficientes},
    )


def resolver_equilibrio(equacao: Texto, concentracoes: Lista) -> Resposta:
    eq = balancear(equacao)
    c = _associar(eq, concentracoes, "concentração")
    if any(v <= 0 for v in c.values()):
        raise ErroCalculo("As concentrações devem ser maiores que zero.")

    def lado(lista: list[str]) -> tuple[str, str, float]:
        formula = "·".join(f"[{s}]" + (f"^{eq.coeficientes[s]}" if eq.coeficientes[s] > 1 else "") for s in lista)
        conta = "·".join(f"({n(c[s])})^{eq.coeficientes[s]}" for s in lista)
        valor = 1.0
        for s in lista:
            valor *= c[s] ** eq.coeficientes[s]
        return formula, conta, valor

    try:
        (f1, c1, v1), (f2, c2, v2) = lado(eq.reagentes), lado(eq.produtos)
        kc = _finito(v2 / _finito(v1))
    except OverflowError:
        kc = _finito(float("inf"))
    favorecido = "O equilíbrio favorece os produtos" if kc > 1 else "O equilíbrio favorece os reagentes" if kc < 1 else "O equilíbrio não favorece nenhum dos lados"
    return Resposta(
        materia="quimica", titulo="Constante de equilíbrio", resultado=f"Kc = {n(kc)}; {favorecido}",
        formula=f"Kc = ({f2}) / ({f1})",
        dados={"equação": str(eq), **{f"[{s}]": f"{n(v)} mol/L" for s, v in c.items()}},
        passos=[
            f"Equação balanceada: {eq}",
            f"Kc = ({f2}) / ({f1})",
            f"Kc = [{c2}] / [{c1}] = {n(v2)} / {n(v1)} = {n(kc)}",
        ],
        explicacao="Kc maior que 1 indica que o equilíbrio favorece os produtos; menor que 1, os reagentes. Sólidos e líquidos puros não entram na conta: use 1 para eles. Kc só muda com a temperatura.",
        valores={"kc": kc, "coeficientes": eq.coeficientes},
    )


def resolver_lei_velocidade(k: Numero, concentracoes: Lista, ordens: Lista) -> Resposta:
    if k <= 0:
        raise ErroCalculo("A constante de velocidade (k) deve ser maior que zero.")
    if len(concentracoes) != len(ordens):
        raise ErroCalculo("Informe uma ordem (expoente) para cada concentração.")
    if any(c <= 0 for c in concentracoes) or any(not 0 <= o <= 5 for o in ordens):
        raise ErroCalculo("As concentrações devem ser maiores que zero e as ordens, de 0 a 5.")
    v = k
    for c, o in zip(concentracoes, ordens):
        v *= c**o
    v = _finito(v)
    letras = "ABCDEFGHIJKLMNOPQRST"[: len(ordens)]
    formula = "v = k·" + "·".join(f"[{x}]^{n(o)}" for x, o in zip(letras, ordens))
    conta = "·".join(f"({n(c)})^{n(o)}" for c, o in zip(concentracoes, ordens))
    return Resposta(
        materia="quimica", titulo="Lei da velocidade", resultado=f"v = {n(v)} mol/(L·s)", formula=formula,
        dados={"k": n(k), **{f"[{x}]": f"{n(c)} mol/L" for x, c in zip(letras, concentracoes)}},
        passos=[formula, f"v = {n(k)}·{conta} = {n(v)}", f"Ordem global da reação: {' + '.join(map(n, ordens))} = {n(sum(ordens))}"],
        explicacao="As ordens são obtidas em experimentos. Só na reação elementar, que ocorre em uma etapa, elas são iguais aos coeficientes. Se a ordem é 2, dobrar a concentração quadruplica a velocidade.",
        valores={"velocidade": v, "ordem_global": sum(ordens)},
    )


def resolver_pilha(especie1: Texto, potencial1: Numero, especie2: Texto, potencial2: Numero) -> Resposta:
    if potencial1 == potencial2:
        raise ErroCalculo("Com potenciais iguais, não há corrente: os potenciais devem ser diferentes.")
    (e_an, anodo), (e_cat, catodo) = sorted([(potencial1, especie1.strip()), (potencial2, especie2.strip())])
    ddp = para_float(Fraction(str(e_cat)) - Fraction(str(e_an)))
    return Resposta(
        materia="quimica", titulo="Pilha", resultado=f"ΔE° = {n(ddp)} V; Cátodo (polo positivo): {catodo}; Ânodo (polo negativo): {anodo}",
        formula="ΔE° = E°red(cátodo) - E°red(ânodo)",
        dados={f"E°({especie1.strip()})": f"{n(potencial1)} V", f"E°({especie2.strip()})": f"{n(potencial2)} V"},
        passos=[
            f"Maior potencial de redução: {catodo}, que sofre redução (cátodo, polo positivo)",
            f"Menor potencial de redução: {anodo}, que sofre oxidação (ânodo, polo negativo)",
            f"ΔE° = {n(e_cat)} - {par(e_an)} = {n(ddp)} V",
        ],
        explicacao=f"Os elétrons vão do ânodo ({anodo}) para o cátodo ({catodo}). Informe sempre potenciais de redução; se tiver o de oxidação, troque o sinal.",
        valores={"ddp": ddp, "catodo": catodo, "anodo": anodo},
    )


def resolver_meia_vida(
    inicial: Numero | None = None, final: Numero | None = None, tempo: Numero | None = None, meia_vida: Numero | None = None
) -> Resposta:
    informados = {"m₀": inicial, "m": final, "t": tempo, "P": meia_vida}
    dados = {k: n(v) for k, v in informados.items() if v is not None}
    if len(dados) != 3:
        raise ErroCalculo("Informe exatamente 3 dos 4 dados: quantidade inicial, quantidade final, tempo e meia-vida.")
    exigir_positivos(inicial=inicial, final=final, tempo=tempo, meia_vida=meia_vida)
    if inicial is not None and final is not None:
        if final >= inicial:
            raise ErroCalculo("A quantidade final deve ser menor que a inicial.")
        x = log2(inicial / final)
        passos = [f"2^x = m₀ / m = {n(inicial)} / {n(final)} = {n(inicial / final)}, então x = {n(x)} meias-vidas"]
        if tempo is None:
            tempo = x * meia_vida
            resultado, conta = f"t = {n(tempo)}", f"t = x·P = {n(x)}·{n(meia_vida)}"
        else:
            meia_vida = tempo / x
            resultado, conta = f"P = {n(meia_vida)}", f"P = t / x = {n(tempo)} / {n(x)}"
    else:
        x = tempo / meia_vida
        if x > 900:
            raise ErroCalculo("Passaram meias-vidas demais: a quantidade seria praticamente zero.")
        passos = [f"x = t / P = {n(tempo)} / {n(meia_vida)} = {n(x)} meias-vidas"]
        if final is None:
            final = inicial / 2**x
            resultado, conta = f"m = {n(final)}", f"m = m₀ / 2^x = {n(inicial)} / {n(2**x)}"
        else:
            inicial = final * 2**x
            resultado, conta = f"m₀ = {n(inicial)}", f"m₀ = m·2^x = {n(final)}·{n(2**x)}"
    passos += [f"{conta} = {resultado.split(' = ')[1]}", f"Resta {n(100 * final / inicial)}% da quantidade inicial"]
    return Resposta(
        materia="quimica", titulo="Meia-vida", resultado=f"{resultado}; Resta {n(100 * final / inicial)}% da quantidade inicial",
        formula="m = m₀ / 2^x; x = t / P", dados=dados, passos=passos,
        explicacao="A cada meia-vida (P), a quantidade do radioisótopo cai à metade. Tempo e meia-vida devem estar na mesma unidade.",
        valores={"inicial": inicial, "final": final, "tempo": tempo, "meia_vida": meia_vida, "meias_vidas": x},
    )


def resolver_mistura(concentracoes: Lista, volumes: Lista) -> Resposta:
    if len(concentracoes) != len(volumes) or len(volumes) < 2:
        raise ErroCalculo("Informe ao menos 2 soluções, com uma concentração e um volume para cada.")
    if any(c < 0 for c in concentracoes) or any(v <= 0 for v in volumes):
        raise ErroCalculo("Os volumes devem ser maiores que zero e as concentrações não podem ser negativas.")
    cs, vs = ([Fraction(str(x)) for x in lista] for lista in (concentracoes, volumes))
    soluto, total = sum(c * v for c, v in zip(cs, vs)), sum(vs)
    final = para_float(soluto / total)
    return Resposta(
        materia="quimica", titulo="Mistura de soluções", resultado=f"C = {n(final)}; Volume total = {n(total)}",
        formula="C = (C₁·V₁ + C₂·V₂ + …) / (V₁ + V₂ + …)",
        dados={f"solução {i}": f"C = {n(c)}, V = {n(v)}" for i, (c, v) in enumerate(zip(cs, vs), 1)},
        passos=[
            f"Soluto total: {' + '.join(f'{n(c)}·{n(v)}' for c, v in zip(cs, vs))} = {n(soluto)}",
            f"Volume total: {' + '.join(map(n, vs))} = {n(total)}",
            f"C = {n(soluto)} / {n(total)} = {n(final)}",
        ],
        explicacao="Vale para soluções do mesmo soluto, que não reagem entre si. A concentração final fica sempre entre a menor e a maior. Use as mesmas unidades em todas as soluções.",
        valores={"concentracao": final, "volume": para_float(total)},
    )
