"""Escalas de temperatura, trocas de calor e termodinâmica."""

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.comum.validacao import exigir_positivos

n = numero


def resolver_temperatura(celsius: Numero | None = None, fahrenheit: Numero | None = None, kelvin: Numero | None = None) -> Resposta:
    informados = {"°C": celsius, "°F": fahrenheit, "K": kelvin}
    dados = {k: v for k, v in informados.items() if v is not None}
    if len(dados) != 1:
        raise ErroCalculo("Informe exatamente 1 temperatura: Celsius, Fahrenheit ou Kelvin.")
    escala, valor = next(iter(dados.items()))
    passos = []
    if escala == "°F":
        c = (valor - 32) * 5 / 9
        passos.append(f"C = 5·(F - 32) / 9 = 5·({n(valor)} - 32) / 9 = {n(c)} °C")
    elif escala == "K":
        c = valor - 273
        passos.append(f"C = K - 273 = {n(valor)} - 273 = {n(c)} °C")
    else:
        c = valor
    f, k = c * 9 / 5 + 32, c + 273
    if k < -1e-9:
        raise ErroCalculo("Essa temperatura fica abaixo do zero absoluto (0 K, ou -273 °C).")
    if escala != "°F":
        passos.append(f"F = 9·C / 5 + 32 = 9·{par(c)} / 5 + 32 = {n(f)} °F")
    if escala != "K":
        passos.append(f"K = C + 273 = {n(c)} + 273 = {n(k)} K")
    return Resposta(
        materia="fisica", titulo="Escalas de temperatura", resultado=f"{n(c)} °C = {n(f)} °F = {n(k)} K",
        formula="C / 5 = (F - 32) / 9 = (K - 273) / 5", dados={"temperatura": f"{n(valor)} {escala}"}, passos=passos,
        explicacao="A água congela a 0 °C (32 °F, 273 K) e ferve a 100 °C (212 °F, 373 K) ao nível do mar. O valor exato do zero Celsius é 273,15 K, arredondado para 273 no ensino médio.",
        valores={"celsius": c, "fahrenheit": f, "kelvin": k},
    )


def resolver_equilibrio(m1: Numero, c1: Numero, t1: Numero, m2: Numero, c2: Numero, t2: Numero) -> Resposta:
    exigir_positivos(m1=m1, c1=c1, m2=m2, c2=c2)
    a, b = m1 * c1, m2 * c2
    tf = (a * t1 + b * t2) / (a + b)
    q = a * (tf - t1)
    return Resposta(
        materia="fisica", titulo="Equilíbrio térmico", resultado=f"Temperatura final = {n(tf)} °C",
        formula="Q₁ + Q₂ = 0, com Q = m·c·(Tf - T)",
        dados={"corpo 1": f"{n(m1)} g, {n(c1)} cal/(g·°C), {n(t1)} °C", "corpo 2": f"{n(m2)} g, {n(c2)} cal/(g·°C), {n(t2)} °C"},
        passos=[
            f"{n(m1)}·{n(c1)}·(Tf - {par(t1)}) + {n(m2)}·{n(c2)}·(Tf - {par(t2)}) = 0",
            f"Capacidades térmicas: C₁ = {n(a)} cal/°C e C₂ = {n(b)} cal/°C",
            f"Tf = (C₁·T₁ + C₂·T₂) / (C₁ + C₂) = ({n(a)}·{par(t1)} + {n(b)}·{par(t2)}) / {n(a + b)} = {n(tf)} °C",
            f"Calor trocado: {n(abs(q))} cal",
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
        energia_interna = calor - trabalho
        resultado, conta = f"ΔU = {n(energia_interna)} J", f"ΔU = Q - τ = {n(calor)} - {par(trabalho)}"
    elif calor is None:
        calor = energia_interna + trabalho
        resultado, conta = f"Q = {n(calor)} J", f"Q = ΔU + τ = {n(energia_interna)} + {par(trabalho)}"
    else:
        trabalho = calor - energia_interna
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
    passos.append(f"η = τ / Q₁ = {n(trabalho)} / {n(calor_quente)} = {n(rendimento)} = {n(rendimento * 100)}%")
    valores = {"calor_quente": calor_quente, "calor_frio": calor_frio, "trabalho": trabalho, "rendimento": rendimento}
    explicacao = "Pela 2ª lei da termodinâmica, nenhuma máquina transforma todo o calor recebido em trabalho."
    if t_quente is not None:
        if t_fria >= t_quente:
            raise ErroCalculo("A temperatura da fonte quente deve ser maior que a da fonte fria.")
        carnot = 1 - t_fria / t_quente
        dados |= {"T₁": f"{n(t_quente)} K", "T₂": f"{n(t_fria)} K"}
        passos.append(f"Rendimento máximo (Carnot): 1 - T₂ / T₁ = 1 - {n(t_fria)} / {n(t_quente)} = {n(carnot * 100)}%")
        possivel = rendimento <= carnot * (1 + 1e-9)
        valores |= {"carnot": carnot, "possivel": possivel}
        explicacao += " O rendimento está dentro do limite de Carnot." if possivel else " O rendimento passa do limite de Carnot: essa máquina é impossível."
    return Resposta(
        materia="fisica", titulo="Máquina térmica", resultado=f"η = {n(rendimento * 100)}%",
        formula="Q₁ = τ + Q₂; η = τ / Q₁; Carnot: η = 1 - T₂ / T₁", dados=dados, passos=passos,
        explicacao=explicacao, valores=valores,
    )
