"""Espelhos esféricos, lentes e refração."""

from math import asin, degrees, radians, sin

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.comum.validacao import exigir_positivos

n = numero


def resolver_imagem(foco: Numero | None = None, objeto: Numero | None = None, imagem: Numero | None = None) -> Resposta:
    informados = {"f": foco, "p": objeto, "p'": imagem}
    dados = {k: f"{n(v)} cm" for k, v in informados.items() if v is not None}
    if len(dados) != 2:
        raise ErroCalculo("Informe exatamente 2 dos 3 dados: distância focal, distância do objeto e distância da imagem.")
    exigir_positivos(objeto=objeto)
    if foco == 0 or imagem == 0:
        raise ErroCalculo("As distâncias não podem ser zero.")
    if foco is None:
        x, y, sinal, falta = objeto, imagem, 1, "f"
        conta = f"1 / f = 1 / p + 1 / p' = 1 / {n(objeto)} + 1 / {par(imagem)}"
    elif imagem is None:
        x, y, sinal, falta = foco, objeto, -1, "p'"
        conta = f"1 / p' = 1 / f - 1 / p = 1 / {par(foco)} - 1 / {n(objeto)}"
    else:
        x, y, sinal, falta = foco, imagem, -1, "p"
        conta = f"1 / p = 1 / f - 1 / p' = 1 / {par(foco)} - 1 / {par(imagem)}"
    # 1 / x ± 1 / y = (y ± x) / (x·y)
    denominador = y + sinal * x
    if abs(denominador) <= 1e-12 * max(abs(x), abs(y)):
        raise ErroCalculo("Os raios saem paralelos e a imagem se forma no infinito (imagem imprópria)." if falta == "p'"
                          else "Com esses dados, a distância procurada seria infinita.")
    achado = x * y / denominador
    if falta == "f":
        foco = achado
    elif falta == "p'":
        imagem = achado
    else:
        objeto = achado
        if objeto <= 0:
            raise ErroCalculo("Esses dados não correspondem a um objeto real. Confira os sinais de f e p'.")
    aumento = -imagem / objeto
    tamanho = "do mesmo tamanho" if abs(abs(aumento) - 1) < 1e-9 else "maior" if abs(aumento) > 1 else "menor"
    natureza = f"{'real' if imagem > 0 else 'virtual'}, {'invertida' if aumento < 0 else 'direita'} e {tamanho}"
    return Resposta(
        materia="fisica", titulo="Espelhos esféricos e lentes",
        resultado=f"{falta} = {n(achado)} cm; Aumento: A = {n(aumento)}; Imagem {natureza}",
        formula="1 / f = 1 / p + 1 / p'; A = -p' / p", dados=dados,
        passos=[
            f"{conta} = {n(1 / achado)}",
            f"{falta} = {n(achado)} cm",
            f"Aumento: A = -p' / p = -{par(imagem)} / {n(objeto)} = {n(aumento)}",
            f"Imagem {natureza}, em relação ao objeto",
        ],
        explicacao="f é positivo no espelho côncavo e na lente convergente, e negativo no espelho convexo e na lente divergente. p' positivo indica imagem real; negativo, virtual.",
        valores={"foco": foco, "objeto": objeto, "imagem": imagem, "aumento": aumento},
    )


def resolver_refracao(n1: Numero, n2: Numero, angulo: Numero) -> Resposta:
    if n1 < 1 or n2 < 1:
        raise ErroCalculo("O índice de refração é sempre maior ou igual a 1.")
    if not 0 <= angulo < 90:
        raise ErroCalculo("O ângulo de incidência, medido a partir da normal, deve ir de 0° até menos de 90°.")
    seno = n1 * sin(radians(angulo)) / n2
    passos = [
        "n₁·sen θ₁ = n₂·sen θ₂, então sen θ₂ = n₁·sen θ₁ / n₂",
        f"sen θ₂ = {n(n1)}·sen {n(angulo)}° / {n(n2)} = {n(seno)}",
    ]
    valores: dict = {"seno": seno, "angulo_limite": None}
    if n1 > n2:
        limite = degrees(asin(n2 / n1))
        passos.append(f"Ângulo limite: sen L = n₂ / n₁ = {n(n2 / n1)}, então L = {n(limite)}°")
        valores["angulo_limite"] = limite
    if seno > 1 + 1e-12:
        passos.append("Nenhum ângulo tem seno maior que 1: a luz não consegue passar, e há reflexão total")
        resultado, valores["angulo"] = "Reflexão total: a luz não passa para o meio 2", None
        explicacao = "O ângulo de incidência passa do ângulo limite, então toda a luz é refletida. É o princípio da fibra óptica."
    else:
        saida = degrees(asin(min(1.0, seno)))
        resultado, valores["angulo"] = f"θ₂ = {n(saida)}°", saida
        passos.append(f"θ₂ = {n(saida)}°")
        if angulo == 0:
            explicacao = "A luz chega perpendicular à superfície: ela muda de velocidade, mas não desvia."
        elif n1 == n2:
            explicacao = "Os dois meios têm o mesmo índice de refração: a luz segue com a mesma velocidade e não desvia."
        else:
            explicacao = "Ao passar para um meio mais refringente (n maior), a luz se aproxima da normal; para um menos refringente, ela se afasta."
    return Resposta(
        materia="fisica", titulo="Refração (lei de Snell)", resultado=resultado, formula="n₁·sen θ₁ = n₂·sen θ₂",
        dados={"n₁": n(n1), "n₂": n(n2), "θ₁": f"{n(angulo)}°"}, passos=passos, explicacao=explicacao, valores=valores,
    )
