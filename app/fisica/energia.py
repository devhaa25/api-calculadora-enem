"""Trabalho, potência e conservação da energia mecânica."""

from math import cos, radians, sqrt

from app.comum.formato import agrupado, numero
from app.comum.modelos import ErroCalculo, Resposta
from app.comum.validacao import exigir_positivos, sem_sujeira


def resolver_trabalho(forca: float, deslocamento: float, angulo: float = 0, tempo: float | None = None) -> Resposta:
    if forca < 0 or deslocamento < 0:
        raise ErroCalculo("Use os módulos da força e do deslocamento. O sentido é dado pelo ângulo.")
    if not 0 <= angulo <= 180:
        raise ErroCalculo("O ângulo deve estar entre 0° e 180°.")
    exigir_positivos(tempo=tempo)

    # O arredondamento faz cos 90° valer exatamente zero.
    cosseno = round(cos(radians(angulo)), 12)
    trabalho = forca * deslocamento * cosseno + 0.0
    tipo = "motor (a favor do movimento)" if trabalho > 0 else "resistente (contra o movimento)" if trabalho < 0 else "nulo"
    dados = {"F": f"{numero(forca)} N", "d": f"{numero(deslocamento)} m", "θ": f"{numero(angulo)}°"}
    passos = [
        "τ = F·d·cos θ",
        f"τ = {numero(forca)}·{numero(deslocamento)}·cos {numero(angulo)}° = {numero(trabalho)} J",
    ]
    resultado = f"τ = {numero(trabalho)} J"
    valores = {"trabalho": trabalho}
    if tempo is not None:
        potencia = trabalho / tempo
        dados["t"] = f"{numero(tempo)} s"
        passos.append(f"Potência média: P = τ / t = {numero(trabalho)} / {agrupado(tempo)} = {numero(potencia)} W")
        resultado += f"; P = {numero(potencia)} W"
        valores["potencia"] = potencia
    return Resposta(
        materia="fisica",
        titulo="Trabalho de uma força constante",
        resultado=resultado,
        formula="τ = F·d·cos θ; P = τ / t",
        dados=dados,
        passos=passos,
        explicacao=f"O trabalho mede a energia transferida pela força. Neste caso, ele é {tipo}.",
        valores=valores,
    )


def resolver_energia_mecanica(
    massa: float, v0: float, h0: float, v: float | None = None, h: float | None = None, g: float = 10
) -> Resposta:
    """Sem atrito: dado o estado inicial, acha v na altura h, ou a altura em que a velocidade é v."""
    if (v is None) == (h is None):
        raise ErroCalculo("Informe a altura final (h) para achar a velocidade, ou a velocidade final (v) para achar a altura.")
    exigir_positivos(massa=massa, g=g)
    if v0 < 0 or (v is not None and v < 0):
        raise ErroCalculo("Use o módulo das velocidades (valores positivos).")

    cinetica0, potencial0 = massa * v0**2 / 2, massa * g * h0
    total = sem_sujeira(cinetica0 + potencial0, cinetica0, potencial0)
    dados = {"m": f"{numero(massa)} kg", "v₀": f"{numero(v0)} m/s", "h₀": f"{numero(h0)} m", "g": f"{numero(g)} m/s²"}
    passos = [
        f"Energia cinética inicial: Ec = m·v₀² / 2 = {numero(massa)}·{agrupado(v0)}² / 2 = {numero(cinetica0)} J",
        f"Energia potencial inicial: Ep = m·g·h₀ = {numero(massa)}·{numero(g)}·{numero(h0)} = {numero(potencial0)} J",
        f"Energia mecânica: Em = Ec + Ep = {numero(total)} J (constante)",
    ]
    if v is None:
        dados["h"] = f"{numero(h)} m"
        quadrado = v0**2 + 2 * g * (h0 - h)
        quadrado = sem_sujeira(quadrado, v0**2, 2 * g * h0, 2 * g * h)
        if quadrado < 0:
            maxima = h0 + v0**2 / (2 * g)
            raise ErroCalculo(f"O corpo não tem energia para chegar a {numero(h)} m. A altura máxima é {numero(maxima)} m.")
        v = sqrt(quadrado)
        potencial, cinetica = massa * g * h, massa * quadrado / 2
        passos += [
            f"Na altura final: Ep = {numero(massa)}·{numero(g)}·{numero(h)} = {numero(potencial)} J",
            f"Ec = Em - Ep = {numero(cinetica)} J",
            f"v = √(2·Ec / m) = {numero(v)} m/s",
        ]
        resultado = f"v = {numero(v)} m/s"
    else:
        dados["v"] = f"{numero(v)} m/s"
        h = sem_sujeira(h0 + (v0**2 - v**2) / (2 * g), h0, v0**2 / (2 * g), v**2 / (2 * g))
        cinetica, potencial = massa * v**2 / 2, massa * g * h
        passos += [
            f"No estado final: Ec = {numero(massa)}·{agrupado(v)}² / 2 = {numero(cinetica)} J",
            f"Ep = Em - Ec = {numero(potencial)} J",
            f"h = Ep / (m·g) = {numero(h)} m",
        ]
        resultado = f"h = {numero(h)} m"
    return Resposta(
        materia="fisica",
        titulo="Conservação da energia mecânica",
        resultado=resultado,
        formula="m·v₀² / 2 + m·g·h₀ = m·v² / 2 + m·g·h",
        dados=dados,
        passos=passos,
        explicacao=(
            "Sem atrito nem resistência do ar, a energia só se transforma entre cinética e potencial, "
            "e a soma das duas não muda. A massa aparece em todos os termos, por isso não altera v nem h."
        ),
        valores={"v": v, "h": h, "energia_mecanica": total, "cinetica_final": cinetica, "potencial_final": potencial},
    )
