"""Aceleração da gravidade em um planeta e 3ª lei de Kepler."""

from app.comum.formato import agrupado, numero
from app.comum.modelos import ErroCalculo, Numero, NumeroGrande, Resposta
from app.comum.validacao import exigir_positivos

n = numero


def resolver_gravidade(massa: Numero, raio: Numero, altitude: Numero = 0, corpo: Numero | None = None) -> Resposta:
    """Massa do astro em 10^24 kg; raio e altitude em 10^6 m."""
    exigir_positivos(**{"massa do astro": massa, "raio": raio})
    exigir_positivos(1e-60, **{"massa do corpo": corpo})
    if altitude < 0:
        raise ErroCalculo("A altitude não pode ser negativa.")
    d = raio + altitude
    g = 66.7 * massa / d**2
    dados = {"M": f"{n(massa)}·10^24 kg", "R": f"{n(raio)}·10^6 m"}
    passos = ["g = G·M / d²"]
    if altitude:
        dados["h"] = f"{n(altitude)}·10^6 m"
        passos.append(f"Distância até o centro: d = R + h = {n(raio)} + {n(altitude)} = {n(d)}, em 10^6 m")
    passos.append(f"Nestas unidades, G vale 66,7: g = 66,7·{agrupado(massa)} / {agrupado(d)}² = {n(g)} m/s²")
    resultado, valores = f"g = {n(g)} m/s²", {"g": g}
    if corpo is not None:
        dados["m"] = f"{n(corpo)} kg"
        valores["peso"] = corpo * g
        passos.append(f"Peso: P = m·g = {n(corpo)}·{n(g)} = {n(corpo * g)} N")
        resultado += f"; P = {n(corpo * g)} N"
    return Resposta(
        materia="fisica", titulo="Aceleração da gravidade e peso", resultado=resultado, formula="g = G·M / d²; P = m·g",
        dados=dados, passos=passos,
        explicacao="A massa do corpo é a mesma em qualquer lugar, mas o peso depende da gravidade do astro. O valor 66,7 é a constante G (6,67·10^-11 N·m²/kg²) já ajustada às unidades dos campos.",
        valores=valores,
    )


def resolver_kepler(
    r1: NumeroGrande | None = None, t1: NumeroGrande | None = None, r2: NumeroGrande | None = None, t2: NumeroGrande | None = None,
) -> Resposta:
    medidas = {"R₁": r1, "T₁": t1, "R₂": r2, "T₂": t2}
    faltam = [k for k, v in medidas.items() if v is None]
    if len(faltam) != 1:
        raise ErroCalculo("Deixe em branco exatamente 1 destes dados: R₁, T₁, R₂ ou T₂.")
    exigir_positivos(**medidas)
    alvo = faltam[0]
    # O astro procurado é x; o outro, já conhecido, é o de referência.
    x, ref = ("1", "2") if alvo[1] == "₁" else ("2", "1")
    ra, ta = (r2, t2) if ref == "2" else (r1, t1)
    indice = {"1": "₁", "2": "₂"}
    rx, tx = f"R{indice[x]}", f"T{indice[x]}"
    rr, tr = f"R{indice[ref]}", f"T{indice[ref]}"
    if alvo[0] == "T":
        r = medidas[rx]
        achado = ta * (r / ra) ** 1.5
        passos = [
            f"Isolando: {tx}² = {tr}²·({rx} / {rr})³",
            f"{tx}² = {agrupado(ta)}²·({n(r)} / {agrupado(ra)})³ = {n(achado**2)}",
            f"{tx} = √{n(achado**2)} = {n(achado)}",
        ]
    else:
        t = medidas[tx]
        achado = ra * (t / ta) ** (2 / 3)
        passos = [
            f"Isolando: {rx}³ = {rr}³·({tx} / {tr})²",
            f"{rx}³ = {agrupado(ra)}³·({n(t)} / {agrupado(ta)})² = {n(achado**3)}",
            f"{rx} = raiz cúbica de {n(achado**3)} = {n(achado)}",
        ]
    medidas[alvo] = achado
    unidade = "T" if alvo[0] == "T" else "R"
    return Resposta(
        materia="fisica", titulo="3ª lei de Kepler", resultado=f"{alvo} = {n(achado)} (na mesma unidade de {unidade}{indice[ref]})",
        formula="T₁² / R₁³ = T₂² / R₂³", dados={k: n(v) for k, v in medidas.items() if k != alvo},
        passos=["T₁² / R₁³ = T₂² / R₂³", *passos],
        explicacao=(
            "1ª lei: as órbitas são elipses, com o Sol em um dos focos. 2ª lei: a linha entre o planeta e o Sol varre áreas iguais em tempos iguais, "
            "por isso ele anda mais rápido perto do Sol. 3ª lei: T² / R³ é igual para todos os corpos que giram em torno do mesmo astro."
        ),
        valores={"r1": medidas["R₁"], "t1": medidas["T₁"], "r2": medidas["R₂"], "t2": medidas["T₂"]},
    )
