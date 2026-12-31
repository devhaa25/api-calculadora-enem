"""Leis de Newton: força resultante e bloco com atrito em plano horizontal ou inclinado."""

from math import cos, radians, sin

from app.comum.formato import agrupado, numero, par
from app.comum.modelos import ErroCalculo, Resposta
from app.comum.validacao import exigir_positivos, sem_sujeira


def resolver_segunda_lei(
    forca: float | None = None, massa: float | None = None, aceleracao: float | None = None
) -> Resposta:
    if [forca, massa, aceleracao].count(None) != 1:
        raise ErroCalculo("Informe exatamente 2 dos 3 dados: força, massa e aceleração.")
    # O mínimo é menor que o comum para caber a massa do elétron, 9,1·10^-31 kg.
    exigir_positivos(1e-60, massa=massa)
    dados = {
        nome: f"{numero(valor)} {unidade}"
        for nome, valor, unidade in (("F", forca, "N"), ("m", massa, "kg"), ("a", aceleracao, "m/s²"))
        if valor is not None
    }
    if forca is None:
        forca = massa * aceleracao
        conta, resultado = f"F = {numero(massa)}·{par(aceleracao)}", f"F = {numero(forca)} N"
    elif aceleracao is None:
        aceleracao = forca / massa
        conta, resultado = f"a = F / m = {numero(forca)} / {agrupado(massa)}", f"a = {numero(aceleracao)} m/s²"
    else:
        if forca * aceleracao <= 0:
            raise ErroCalculo("Para achar a massa, força e aceleração devem ter o mesmo sinal e não podem ser zero.")
        massa = forca / aceleracao
        conta, resultado = f"m = F / a = {numero(forca)} / {agrupado(aceleracao)}", f"m = {numero(massa)} kg"
    return Resposta(
        materia="fisica",
        titulo="2ª lei de Newton",
        resultado=resultado,
        formula="F = m·a",
        dados=dados,
        passos=["F = m·a", conta, resultado],
        explicacao="F é a força resultante, ou seja, a soma vetorial de todas as forças que atuam no corpo.",
        valores={"forca": forca, "massa": massa, "aceleracao": aceleracao},
    )


def resolver_bloco(massa: float, angulo: float = 0, forca: float = 0, atrito: float = 0, g: float = 10) -> Resposta:
    """Bloco que parte do repouso. Força positiva aponta para cima do plano (ou para a frente)."""
    exigir_positivos(massa=massa, g=g)
    if not 0 <= angulo < 90:
        raise ErroCalculo("O ângulo do plano deve estar entre 0° e 90° (sem incluir 90°).")
    if atrito < 0:
        raise ErroCalculo("O coeficiente de atrito não pode ser negativo.")

    peso = massa * g
    px, normal = peso * sin(radians(angulo)), peso * cos(radians(angulo))
    # Com 10 N para cima e 10 N para baixo sobraria 10^-15 N, e não 0.
    ativa = sem_sujeira(forca - px, forca, peso)
    atrito_max = atrito * normal
    passos = [f"Peso: P = m·g = {numero(massa)}·{numero(g)} = {numero(peso)} N"]
    if angulo:
        passos += [
            f"Componente ao longo do plano: Px = P·sen {numero(angulo)}° = {numero(px)} N",
            f"Normal: N = P·cos {numero(angulo)}° = {numero(normal)} N",
            f"Força ao longo do plano, sem o atrito: F - Px = {numero(forca)} - {numero(px)} = {numero(ativa)} N",
        ]
    else:
        passos += [
            f"Normal: no plano horizontal, N = P = {numero(normal)} N",
            f"Força ao longo do plano, sem o atrito: {numero(forca)} N",
        ]
    passos.append(f"Atrito máximo: Fat = μ·N = {numero(atrito)}·{numero(normal)} = {numero(atrito_max)} N")

    tolerancia = 1e-12 * max(abs(forca), peso)
    if abs(ativa) <= atrito_max + tolerancia:
        aceleracao, atrito_real = 0.0, abs(ativa) if abs(ativa) > tolerancia else 0.0
        passos.append(f"{numero(abs(ativa))} N não supera o atrito máximo, então o bloco fica parado: a = 0")
        resultado = f"O bloco permanece em repouso, com atrito de {numero(atrito_real)} N"
    else:
        sinal = 1 if ativa > 0 else -1
        atrito_real = atrito_max
        aceleracao = sinal * (abs(ativa) - atrito_max) / massa
        if angulo:
            sentido = "para cima do plano" if sinal > 0 else "para baixo do plano"
        else:
            sentido = "no sentido da força"
        modulo = numero(abs(aceleracao))
        passos.append(
            f"a = (força - Fat) / m = ({numero(abs(ativa))} - {numero(atrito_max)}) / {agrupado(massa)} = {modulo} m/s²"
        )
        resultado = f"a = {modulo} m/s², {sentido}"

    return Resposta(
        materia="fisica",
        titulo="Bloco em plano inclinado" if angulo else "Bloco em plano horizontal",
        resultado=resultado,
        formula="Px = P·sen θ; N = P·cos θ; Fat = μ·N; Fr = m·a",
        dados={
            "m": f"{numero(massa)} kg", "θ": f"{numero(angulo)}°", "F": f"{numero(forca)} N",
            "μ": numero(atrito), "g": f"{numero(g)} m/s²",
        },
        passos=passos,
        explicacao=(
            "O atrito se opõe ao deslizamento. O bloco parte do repouso e só se move se a força ao longo do plano "
            "superar o atrito máximo. O cálculo usa o mesmo μ para o atrito estático e o cinético."
        ),
        valores={"aceleracao": aceleracao, "peso": peso, "normal": normal, "atrito": atrito_real},
    )
