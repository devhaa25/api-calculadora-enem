"""Massa molar a partir da fórmula química."""

from app.comum.formato import numero
from app.comum.modelos import Resposta
from app.quimica.formula import MASSAS, contar_atomos


def resolver(formula: str) -> Resposta:
    atomos = contar_atomos(formula)
    parcelas = {s: n * MASSAS[s] for s, n in atomos.items()}
    total = sum(parcelas.values())

    passos = ["Átomos na fórmula: " + ", ".join(f"{s} = {n}" for s, n in atomos.items())]
    passos += [
        f"{s}: {n} × {numero(MASSAS[s])} = {numero(parcelas[s])} g/mol" for s, n in atomos.items()
    ]
    passos.append(f"M = {' + '.join(numero(p) for p in parcelas.values())} = {numero(total)} g/mol")

    return Resposta(
        materia="quimica",
        titulo="Massa molar",
        resultado=f"{numero(total)} g/mol",
        formula="M = soma de (quantidade de átomos × massa atômica)",
        dados={"fórmula": formula.strip()},
        passos=passos,
        explicacao=(
            "A massa molar é a massa de 1 mol da substância (cerca de 6,02·10^23 partículas). "
            "Muitos exercícios arredondam as massas atômicas (O = 16, por exemplo), "
            "então o gabarito pode diferir um pouco."
        ),
        valores={"massa_molar": total, "atomos": atomos},
    )
