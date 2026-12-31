"""Produto de solubilidade e lei da diluição de Ostwald."""

from math import isfinite, sqrt
from typing import Annotated

from pydantic import Field

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Numero, Resposta

n = numero
Indice = Annotated[int, Field(ge=1, le=5)]


def _exigir(**valores: float | None) -> None:
    """As constantes podem ser muito menores que o mínimo de exigir_positivos."""
    for nome, valor in valores.items():
        if valor is not None and valor <= 0:
            raise ErroCalculo(f"O valor de '{nome}' deve ser maior que zero.")


def _finito(x: float) -> float:
    if not isfinite(x) or x == 0:
        raise ErroCalculo("O resultado é grande ou pequeno demais para ser calculado. Confira os valores.")
    return x


def resolver_kps(
    cations: Indice = 1, anions: Indice = 1, solubilidade: Numero | None = None, kps: Numero | None = None
) -> Resposta:
    if (solubilidade is None) == (kps is None):
        raise ErroCalculo("Informe a solubilidade ou o Kps: só um dos dois.")
    _exigir(solubilidade=solubilidade, Kps=kps)
    x, y = cations, anions
    coef, ordem = x**x * y**y, x + y

    def ion(q: int) -> str:
        return "S" if q == 1 else f"({q}·S)^{q}"

    simplificada = f"Kps = {ion(x)}·{ion(y)} = {f'{coef}·' if coef > 1 else ''}S^{ordem}"
    passos = [f"Cada mol dissolvido libera {x} mol de cátions e {y} mol de ânions: [cátion] = {x}·S e [ânion] = {y}·S", simplificada]
    prefixo = f"{coef}·" if coef > 1 else ""
    if kps is None:
        dados = {"S": f"{n(solubilidade)} mol/L"}
        kps = _finito(coef * solubilidade**ordem)
        passos.append(f"Kps = {prefixo}({n(solubilidade)})^{ordem} = {n(kps)}")
        resultado = f"Kps = {n(kps)}"
    else:
        dados = {"Kps": n(kps)}
        solubilidade = _finito((kps / coef) ** (1 / ordem))
        passos.append(f"S^{ordem} = {f'{n(kps)} / {coef} = ' if coef > 1 else ''}{n(kps / coef)}")
        passos.append(f"S = raiz de índice {ordem} de {n(kps / coef)} = {n(solubilidade)} mol/L")
        resultado = f"S = {n(solubilidade)} mol/L"
    passos.append(f"Na solução saturada: [cátion] = {n(x * solubilidade)} mol/L e [ânion] = {n(y * solubilidade)} mol/L")
    return Resposta(
        materia="quimica", titulo="Produto de solubilidade (Kps)", resultado=resultado,
        formula="Kps = [cátion]^x·[ânion]^y = (x·S)^x·(y·S)^y",
        dados={"cátions por fórmula (x)": str(x), "ânions por fórmula (y)": str(y), **dados}, passos=passos,
        explicacao=(
            "O Kps vale para a solução saturada de um sal pouco solúvel em água pura. Se o produto das concentrações passar do Kps, forma-se precipitado. "
            "Só compare a solubilidade de sais pelo Kps quando eles têm a mesma proporção de íons."
        ),
        valores={"kps": kps, "solubilidade": solubilidade, "cation": x * solubilidade, "anion": y * solubilidade},
    )


def resolver_ostwald(
    constante: Numero | None = None, alfa: Numero | None = None, molaridade: Numero | None = None
) -> Resposta:
    if [constante, alfa, molaridade].count(None) != 1:
        raise ErroCalculo("Informe exatamente 2 destes 3 dados: constante de ionização, grau de ionização e molaridade.")
    _exigir(**{"constante de ionização": constante, "grau de ionização": alfa, "molaridade": molaridade})
    if alfa is not None and alfa >= 100:
        raise ErroCalculo("O grau de ionização deve ser menor que 100%: a lei vale para eletrólitos fracos.")
    dados, passos = {}, []
    if constante is not None:
        dados["K"] = n(constante)
    if alfa is not None:
        dados["α"] = f"{n(alfa)}%"
        a = alfa / 100
        passos.append(f"α = {n(alfa)}% = {n(a)}")
    if molaridade is not None:
        dados["ℳ"] = f"{n(molaridade)} mol/L"
    if constante is None:
        constante = _finito(a * a * molaridade / (1 - a))
        passos.append(f"K = α²·ℳ / (1 - α) = ({n(a)})²·{n(molaridade)} / (1 - {n(a)}) = {n(constante)}")
        if alfa <= 5:
            passos.append(f"Como α é pequeno, muitos exercícios usam K ≈ α²·ℳ = {n(a * a * molaridade)}")
        resultado = f"K = {n(constante)}"
    elif molaridade is None:
        molaridade = _finito(constante * (1 - a) / (a * a))
        passos.append(f"ℳ = K·(1 - α) / α² = {n(constante)}·(1 - {n(a)}) / ({n(a)})² = {n(molaridade)} mol/L")
        if alfa <= 5:
            passos.append(f"Como α é pequeno, muitos exercícios usam ℳ ≈ K / α² = {n(constante / (a * a))} mol/L")
        resultado = f"ℳ = {n(molaridade)} mol/L"
    else:
        # Forma da fórmula de Bhaskara que não perde precisão quando α é muito pequeno.
        a = _finito(2 * constante / (constante + sqrt(constante * constante + 4 * constante * molaridade)))
        alfa = 100 * a
        passos += [
            f"ℳ·α² + K·α - K = 0, ou seja, {n(molaridade)}·α² + {n(constante)}·α - {n(constante)} = 0",
            f"A raiz positiva da equação do 2º grau é α = {n(a)} = {n(alfa)}%",
        ]
        if alfa <= 5:
            passos.append(f"Como α é pequeno, muitos exercícios usam α ≈ √(K / ℳ) = {n(100 * sqrt(constante / molaridade))}%")
        resultado = f"α = {n(alfa)}%"
    ions = a * molaridade
    passos.append(f"Concentração do íon formado ([H⁺] nos ácidos, [OH⁻] nas bases) = α·ℳ = {n(ions)} mol/L")
    return Resposta(
        materia="quimica", titulo="Constante de ionização (lei de Ostwald)", resultado=resultado,
        formula="K = α²·ℳ / (1 - α)", dados=dados, passos=passos,
        explicacao=(
            "Vale para ácidos e bases fracos que liberam um só H⁺ ou OH⁻. K só muda com a temperatura; por isso, ao diluir (menor ℳ), o grau de ionização α aumenta."
        ),
        valores={"constante": constante, "alfa": alfa, "molaridade": molaridade, "ions": ions},
    )
