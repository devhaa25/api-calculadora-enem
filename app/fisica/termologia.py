"""Trocas de calor e termodinâmica."""

from app.comum.formato import agrupado, numero, par
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.comum.validacao import exigir_positivos, sem_sujeira

n = numero
ZERO_ABSOLUTO = -273.15


def resolver_equilibrio(m1: Numero, c1: Numero, t1: Numero, m2: Numero, c2: Numero, t2: Numero) -> Resposta:
    exigir_positivos(m1=m1, c1=c1, m2=m2, c2=c2)
    if min(t1, t2) < ZERO_ABSOLUTO:
        raise ErroCalculo("Nenhuma temperatura fica abaixo de -273 °C, o zero absoluto. Confira os valores.")
    a, b = m1 * c1, m2 * c2
    tf = sem_sujeira(a * t1 + b * t2, a * t1, b * t2) / (a + b)
    q = a * sem_sujeira(tf - t1, tf, t1)
    return Resposta(
        materia="fisica", titulo="Equilíbrio térmico", resultado=f"Temperatura final: Tf = {n(tf)} °C; Calor trocado: {n(abs(q))} cal",
        formula="Q = m·c·(Tf - T); Q₁ + Q₂ = 0",
        dados={"corpo 1": f"{n(m1)} g, {n(c1)} cal/(g·°C), {n(t1)} °C", "corpo 2": f"{n(m2)} g, {n(c2)} cal/(g·°C), {n(t2)} °C"},
        passos=[
            f"{n(m1)}·{n(c1)}·(Tf - {par(t1)}) + {n(m2)}·{n(c2)}·(Tf - {par(t2)}) = 0",
            f"Capacidades térmicas: C₁ = {n(a)} cal/°C e C₂ = {n(b)} cal/°C",
            f"Tf = (C₁·T₁ + C₂·T₂) / (C₁ + C₂) = ({n(a)}·{par(t1)} + {n(b)}·{par(t2)}) / {n(a + b)} = {n(tf)} °C",
            f"Calor do corpo 1: Q₁ = C₁·(Tf - T₁) = {n(a)}·({n(tf)} - {par(t1)}) = {n(q)} cal",
            "Os corpos já estavam na mesma temperatura: não há troca de calor" if q == 0
            else f"O corpo 1 {'recebe' if q > 0 else 'cede'} {n(abs(q))} cal, e o corpo 2 {'cede' if q > 0 else 'recebe'} o mesmo valor",
        ],
        explicacao="O calor cedido pelo corpo mais quente é igual ao recebido pelo mais frio. O cálculo supõe um sistema isolado e sem mudança de estado físico.",
        valores={"temperatura_final": tf, "calor_trocado": abs(q)},
    )


def resolver_primeira_lei(calor: Numero | None = None, trabalho: Numero | None = None, energia_interna: Numero | None = None) -> Resposta:
    informados = {"Q": calor, "τ": trabalho, "ΔU": energia_interna}
    dados = {k: f"{n(v)} J" for k, v in informados.items() if v is not None}
    if len(dados) != 2:
        raise ErroCalculo("Informe exatamente 2 dos 3 dados: calor, trabalho e variação da energia interna.")
    if energia_interna is None:
        energia_interna = sem_sujeira(calor - trabalho, calor, trabalho)
        resultado, conta = f"ΔU = {n(energia_interna)} J", f"ΔU = Q - τ = {n(calor)} - {par(trabalho)}"
    elif calor is None:
        calor = sem_sujeira(energia_interna + trabalho, energia_interna, trabalho)
        resultado, conta = f"Q = {n(calor)} J", f"Q = ΔU + τ = {n(energia_interna)} + {par(trabalho)}"
    else:
        trabalho = sem_sujeira(calor - energia_interna, calor, energia_interna)
        resultado, conta = f"τ = {n(trabalho)} J", f"τ = Q - ΔU = {n(calor)} - {par(energia_interna)}"
    efeito = "aumenta: o gás esquenta" if energia_interna > 0 else "diminui: o gás esfria" if energia_interna < 0 else "não muda: a temperatura é constante"
    return Resposta(
        materia="fisica", titulo="1ª lei da termodinâmica", resultado=resultado, formula="ΔU = Q - τ", dados=dados,
        passos=["ΔU = Q - τ", f"{conta} = {resultado.split(' = ')[1]}"],
        explicacao=f"Q é positivo quando o gás recebe calor, e τ é positivo quando o gás se expande. Aqui, a energia interna {efeito}.",
        valores={"calor": calor, "trabalho": trabalho, "energia_interna": energia_interna},
    )


def resolver_maquina(
    calor_quente: Numero | None = None, calor_frio: Numero | None = None, trabalho: Numero | None = None,
    t_quente: Numero | None = None, t_fria: Numero | None = None,
) -> Resposta:
    energias = [calor_quente, calor_frio, trabalho]
    if energias.count(None) != 1:
        raise ErroCalculo("Informe exatamente 2 destes dados: calor recebido, calor rejeitado e trabalho.")
    if (t_quente is None) != (t_fria is None):
        raise ErroCalculo("Para o rendimento de Carnot, informe as duas temperaturas, em kelvin.")
    exigir_positivos(calor_quente=calor_quente, calor_frio=calor_frio, trabalho=trabalho, t_quente=t_quente, t_fria=t_fria)
    dados = {k: f"{n(v)} J" for k, v in zip(("Q₁", "Q₂", "τ"), energias) if v is not None}
    if calor_quente is None:
        calor_quente = calor_frio + trabalho
        passos = [f"Q₁ = τ + Q₂ = {n(trabalho)} + {n(calor_frio)} = {n(calor_quente)} J"]
    elif trabalho is None:
        trabalho = calor_quente - calor_frio
        passos = [f"τ = Q₁ - Q₂ = {n(calor_quente)} - {n(calor_frio)} = {n(trabalho)} J"]
    else:
        calor_frio = calor_quente - trabalho
        passos = [f"Q₂ = Q₁ - τ = {n(calor_quente)} - {n(trabalho)} = {n(calor_frio)} J"]
    if trabalho <= 0 or calor_frio <= 0:
        raise ErroCalculo("Uma máquina térmica rejeita sempre parte do calor: Q₁ deve ser maior que Q₂ e que o trabalho.")
    rendimento = trabalho / calor_quente
    achada = passos[0].split(" = ")
    resultado = f"{achada[0]} = {achada[-1]}; Rendimento: η = {n(rendimento * 100)}%"
    passos.append(f"η = τ / Q₁ = {n(trabalho)} / {agrupado(calor_quente)} = {n(rendimento)} = {n(rendimento * 100)}%")
    valores = {"calor_quente": calor_quente, "calor_frio": calor_frio, "trabalho": trabalho, "rendimento": rendimento}
    explicacao = "Pela 2ª lei da termodinâmica, nenhuma máquina transforma todo o calor recebido em trabalho."
    if t_quente is not None:
        if t_fria >= t_quente:
            raise ErroCalculo("A temperatura da fonte quente deve ser maior que a da fonte fria.")
        carnot = 1 - t_fria / t_quente
        dados |= {"T₁": f"{n(t_quente)} K", "T₂": f"{n(t_fria)} K"}
        passos.append(f"Rendimento máximo (Carnot): 1 - T₂ / T₁ = 1 - {n(t_fria)} / {agrupado(t_quente)} = {n(carnot * 100)}%")
        possivel = rendimento <= carnot * (1 + 1e-9)
        valores |= {"carnot": carnot, "possivel": possivel}
        resultado += f"; Rendimento máximo (Carnot): {n(carnot * 100)}%"
        if not possivel:
            resultado += "; Máquina impossível: passa do limite de Carnot"
            passos.append(f"{n(rendimento * 100)}% é maior que {n(carnot * 100)}%: essa máquina não pode existir")
        explicacao += " O rendimento está dentro do limite de Carnot." if possivel else " O rendimento passa do limite de Carnot: essa máquina é impossível."
    return Resposta(
        materia="fisica", titulo="Máquina térmica", resultado=resultado,
        formula="Q₁ = τ + Q₂; η = τ / Q₁; Carnot: η = 1 - T₂ / T₁", dados=dados, passos=passos,
        explicacao=explicacao, valores=valores,
    )
