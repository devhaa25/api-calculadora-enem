"""Porcentagem, escala e divisão em partes proporcionais."""

from typing import Literal

from app.comum.formato import exato, numero, para_float
from app.comum.modelos import ErroCalculo, Lista, Numero, Resposta
from app.comum.validacao import exigir_positivos
from app.matematica.texto import fracao, par_exato

n = numero
EM_CM = {"cm": 1, "m": 100, "km": 100_000}


def resolver_porcentagem(parte: Numero | None = None, total: Numero | None = None, taxa: Numero | None = None) -> Resposta:
    if [parte, total, taxa].count(None) != 1:
        raise ErroCalculo("Informe exatamente 2 destes 3 dados: parte, total e porcentagem.")
    exigir_positivos(parte=parte, total=total, porcentagem=taxa)
    dados = {}
    if parte is not None:
        dados["parte"] = n(parte)
    if total is not None:
        dados["total"] = n(total)
    if taxa is not None:
        dados["porcentagem"] = f"{n(taxa)}%"
    if taxa is None:
        taxa = para_float(100 * fracao(parte) / fracao(total))
        resultado = f"{n(taxa)}%"
        passos = [f"Parte sobre o total: {n(parte)} / {n(total)} = {n(taxa / 100)}", f"Vezes 100: {n(taxa / 100)}·100 = {n(taxa)}%"]
    elif parte is None:
        parte = para_float(fracao(taxa) * fracao(total) / 100)
        resultado = f"Parte = {n(parte)}"
        passos = [f"{n(taxa)}% = {n(taxa)} / 100 = {n(taxa / 100)}", f"Parte = {n(taxa / 100)}·{n(total)} = {n(parte)}"]
    else:
        total = para_float(100 * fracao(parte) / fracao(taxa))
        resultado = f"Total = {n(total)}"
        passos = [f"{n(taxa)}% = {n(taxa)} / 100 = {n(taxa / 100)}", f"Total = {n(parte)} / {n(taxa / 100)} = {n(total)}"]
    return Resposta(
        materia="matematica", titulo="Porcentagem", resultado=resultado, formula="porcentagem = 100·parte / total",
        dados=dados, passos=passos,
        explicacao="Porcentagem é uma fração de denominador 100: 25% = 25/100 = 0,25. O total é sempre o valor que vem depois de “de”, como em 25% de 80.",
        valores={"parte": parte, "total": total, "taxa": taxa},
    )


def resolver_escala(
    desenho: Numero | None = None, real: Numero | None = None, unidade: Literal["cm", "m", "km"] = "m",
    denominador: Numero | None = None,
) -> Resposta:
    """Escala 1 : denominador. A medida do desenho é sempre em cm."""
    if [desenho, real, denominador].count(None) != 1:
        raise ErroCalculo("Informe exatamente 2 destes 3 dados: medida no desenho, medida real e escala.")
    exigir_positivos(**{"medida no desenho": desenho, "medida real": real, "escala": denominador})
    cm = EM_CM[unidade]
    dados = {}
    if desenho is not None:
        dados["desenho"] = f"{n(desenho)} cm"
    if real is not None:
        dados["real"] = f"{n(real)} {unidade}"
    if denominador is not None:
        dados["escala"] = f"1 : {n(denominador)}"
    passos = []
    if real is not None:
        real_cm = fracao(real) * cm
        if cm > 1:
            passos.append(f"Tudo na mesma unidade: {n(real)} {unidade} = {n(real)}·{cm} = {n(real_cm)} cm")
    if denominador is None:
        denominador = para_float(real_cm / fracao(desenho))
        resultado = f"Escala 1 : {n(denominador)}"
        passos.append(f"E = {n(desenho)} / {n(real_cm)} = 1 / {n(denominador)}")
    elif real is None:
        real_cm = fracao(desenho) * fracao(denominador)
        real = para_float(real_cm / cm)
        resultado = f"Medida real = {n(real)} {unidade}"
        passos.append(f"Medida real = {n(desenho)}·{n(denominador)} = {n(real_cm)} cm")
        if cm > 1:
            passos.append(f"Em {unidade}: {n(real_cm)} / {cm} = {n(real)} {unidade}")
    else:
        desenho = para_float(real_cm / fracao(denominador))
        resultado = f"Medida no desenho = {n(desenho)} cm"
        passos.append(f"Desenho = {n(real_cm)} / {n(denominador)} = {n(desenho)} cm")
    passos.append(
        f"1 cm no desenho vale {n(denominador)} cm na realidade; 1 cm² vale {n(denominador)}² = {n(denominador ** 2)} cm²"
    )
    return Resposta(
        materia="matematica", titulo="Escala", resultado=resultado, formula="E = medida no desenho / medida real",
        dados=dados, passos=passos,
        explicacao="A escala compara o desenho com a realidade, na mesma unidade. As áreas variam com o quadrado da escala, e os volumes, com o cubo.",
        valores={"desenho": desenho, "real": real, "denominador": denominador},
    )


def resolver_divisao_proporcional(total: Numero, pesos: Lista, tipo: Literal["direta", "inversa"] = "direta") -> Resposta:
    exigir_positivos(total=total)
    if len(pesos) < 2 or any(p < 1e-12 for p in pesos):
        raise ErroCalculo("Informe ao menos dois números, todos maiores que zero.")
    usados = [fracao(p) if tipo == "direta" else 1 / fracao(p) for p in pesos]
    soma = sum(usados)
    k = fracao(total) / soma
    partes = [k * p for p in usados]
    passos = []
    if tipo == "inversa":
        passos.append("Na divisão inversa, use o inverso de cada número: " + "; ".join(f"1/{n(p)}" for p in pesos))
    passos += [
        f"Soma: {' + '.join(map(exato, usados))} = {exato(soma)}",
        f"Constante de proporcionalidade: k = {n(total)} / {par_exato(soma)} = {exato(k)}",
        *(f"Parte {i}: {par_exato(k)}·{par_exato(p)} = {exato(x)}" for i, (p, x) in enumerate(zip(usados, partes), 1)),
    ]
    return Resposta(
        materia="matematica", titulo=f"Divisão {tipo}mente proporcional", resultado="Partes: " + "; ".join(map(exato, partes)),
        formula="k = total / soma; parte = k·número" if tipo == "direta" else "k = total / soma dos inversos; parte = k / número",
        dados={"total": n(total), "números": "; ".join(map(n, pesos))}, passos=passos,
        explicacao=(
            "Na divisão direta, quem tem o maior número recebe mais, como no lucro de sócios que investiram valores diferentes. "
            "Na inversa, recebe menos, como em um prêmio dividido conforme as faltas."
        ),
        valores={"k": para_float(k), "partes": [para_float(x) for x in partes]},
    )
