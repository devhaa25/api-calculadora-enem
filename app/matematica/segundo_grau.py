"""Equação do 2º grau pela fórmula de Bhaskara."""

from math import sqrt

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Resposta
from app.matematica.texto import fracao, par_exato


def resolver(a: float, b: float, c: float) -> Resposta:
    if a == 0:
        raise ErroCalculo("O coeficiente 'a' não pode ser zero: a equação seria do 1º grau.")

    # Frações exatas: com float, 0,1x² + 0,2x + 0,1 não daria Δ = 0.
    fa, fb, fc = (fracao(n) for n in (a, b, c))
    delta = fb**2 - 4 * fa * fc
    xv, yv = float(-fb / (2 * fa)), float(-delta / (4 * fa))

    passos = [
        "Δ = b² - 4·a·c",
        f"Δ = {par_exato(fb)}² - 4·{par_exato(fa)}·{par_exato(fc)}",
        f"Δ = {numero(delta)}",
    ]
    if delta < 0:
        raizes = []
        resultado = "Não há raízes reais"
        passos.append("Como Δ < 0, não existe raiz quadrada real de Δ.")
        explicacao = "Com Δ negativo, a parábola não toca o eixo x."
    elif delta == 0:
        raizes = [xv]
        resultado = f"x = {numero(xv)}"
        passos += ["x = -b / (2·a)", f"x = {numero(-b)} / (2·{par(a)}) = {numero(xv)}"]
        explicacao = "Com Δ igual a zero, há duas raízes iguais e a parábola toca o eixo x em um só ponto."
    else:
        raiz = sqrt(delta)
        # Evita subtrair números quase iguais, o que perderia precisão.
        q = -(b + raiz) / 2 if b >= 0 else -(b - raiz) / 2
        x1, x2 = (c / q, q / a) if b >= 0 else (q / a, c / q)
        raizes = [x1 + 0.0, x2 + 0.0]
        resultado = f"x₁ = {numero(x1)}; x₂ = {numero(x2)}"
        passos += [
            "x = (-b ± √Δ) / (2·a)",
            f"x₁ = ({numero(-b)} + {numero(raiz)}) / (2·{par(a)}) = {numero(x1)}",
            f"x₂ = ({numero(-b)} - {numero(raiz)}) / (2·{par(a)}) = {numero(x2)}",
        ]
        explicacao = "Com Δ positivo, há duas raízes reais diferentes: os pontos em que a parábola corta o eixo x."

    passos += [
        f"Vértice: xv = -b / (2·a) = {numero(xv)}",
        f"Vértice: yv = -Δ / (4·a) = {numero(yv)}",
    ]
    lado, ponto = ("cima", "mínimo") if a > 0 else ("baixo", "máximo")
    explicacao += f" Como a {'>' if a > 0 else '<'} 0, a concavidade é para {lado} e o vértice é o ponto de {ponto}."

    return Resposta(
        materia="matematica",
        titulo="Equação do 2º grau",
        resultado=resultado,
        formula="x = (-b ± √Δ) / (2·a); Δ = b² - 4·a·c",
        dados={"a": numero(a), "b": numero(b), "c": numero(c)},
        passos=passos,
        explicacao=explicacao,
        valores={"delta": float(delta), "raizes": raizes, "vertice": [xv, yv]},
    )
