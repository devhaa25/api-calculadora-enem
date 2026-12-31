"""Divisão e raízes de polinômios, e binômio de Newton."""

from fractions import Fraction
from math import comb, sqrt
from typing import Annotated

from pydantic import Field

from app.comum.formato import exato, numero, para_float
from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.matematica.texto import fracao, par_exato, polinomio, potencia, raiz_exata, raiz_simplificada, raizes_segundo_grau, soma

Coeficientes = Annotated[list[Numero], Field(min_length=1, max_length=11)]
Inteiros = Annotated[list[Annotated[int, Field(ge=-10_000, le=10_000)]], Field(min_length=2, max_length=9)]


def indice(n: int) -> str:
    return "₀₁₂₃₄₅₆₇₈₉"[n]


def _sem_zeros(coeficientes: list[Fraction]) -> list[Fraction]:
    """Retira os zeros à esquerda, que não mudam o polinômio."""
    i = 0
    while i < len(coeficientes) - 1 and coeficientes[i] == 0:
        i += 1
    return coeficientes[i:]


def _briot_ruffini(p: list[Fraction], raiz: Fraction) -> list[Fraction]:
    """O último número é o resto; os outros formam o quociente."""
    linha = [p[0]]
    for coeficiente in p[1:]:
        linha.append(linha[-1] * raiz + coeficiente)
    return linha


def _passos_briot(p: list[Fraction], raiz: Fraction, linha: list[Fraction]) -> list[str]:
    return [f"Desce o primeiro coeficiente: {exato(p[0])}"] + [
        f"{par_exato(anterior)}·{par_exato(raiz)} + {par_exato(c)} = {exato(novo)}"
        for anterior, c, novo in zip(linha, p[1:], linha[1:])
    ]


def resolver_divisao(dividendo: Coeficientes, divisor: Coeficientes) -> Resposta:
    """Coeficientes do maior grau para o menor, com 0 nos termos que faltam."""
    p, d = (_sem_zeros([fracao(v) for v in lista]) for lista in (dividendo, divisor))
    if d == [0]:
        raise ErroCalculo("O divisor não pode ser o polinômio zero.")
    if len(d) > len(p):
        raise ErroCalculo("O grau do divisor não pode ser maior que o do dividendo: o quociente seria 0.")
    if len(d) == 2 and d[0] == 1:
        raiz = -d[1]
        linha = _briot_ruffini(p, raiz)
        quociente, resto = linha[:-1], linha[-1:]
        metodo = "Briot-Ruffini"
        passos = [
            f"O divisor é {polinomio(d)}, com raiz {exato(raiz)}: dá para usar Briot-Ruffini",
            *_passos_briot(p, raiz, linha),
            "O último número é o resto; os outros são os coeficientes do quociente",
        ]
    else:
        metodo = "o método da chave"
        resto, quociente, passos = p[:], [], []
        for i in range(len(p) - len(d) + 1):
            q = resto[i] / d[0]
            quociente.append(q)
            if q == 0:
                continue
            termo = [q] + [Fraction(0)] * (len(p) - len(d) - i)
            for j, c in enumerate(d):
                resto[i + j] -= q * c
            passos.append(f"Termo {polinomio(termo)} do quociente; subtraindo {par_exato(q) if len(termo) == 1 else polinomio(termo)}·({polinomio(d)}), sobra {polinomio(_sem_zeros(resto))}")
        resto = _sem_zeros(resto[len(quociente):] or [Fraction(0)])
    tq, tr = polinomio(quociente), polinomio(resto)
    return Resposta(
        materia="matematica",
        titulo="Divisão de polinômios",
        resultado=f"Quociente: {tq}; Resto: {tr}",
        formula="D(x) = d(x)·Q(x) + R(x)",
        dados={"D(x)": polinomio(p), "d(x)": polinomio(d)},
        passos=[*passos, f"Conferindo: {polinomio(p)} = ({polinomio(d)})·({tq}) + ({tr})"],
        explicacao=(
            f"A conta usou {metodo}. Pelo teorema do resto, o resto da divisão por x - a é D(a). "
            + ("Como o resto é zero, a divisão é exata e as raízes do divisor também são raízes do dividendo." if resto == [0] else "O grau do resto é sempre menor que o do divisor.")
        ),
        valores={"quociente": [para_float(v) for v in quociente], "resto": [para_float(v) for v in resto]},
    )


def _divisores(n: int) -> list[int]:
    n = abs(n)
    return [i for i in range(1, n + 1) if n % i == 0]


def _raiz_racional(p: list[Fraction]) -> Fraction | None:
    candidatos = {Fraction(a, b) for a in _divisores(int(p[-1])) for b in _divisores(int(p[0]))}
    for c in sorted(candidatos):
        for r in (c, -c):
            if _briot_ruffini(p, r)[-1] == 0:
                return r
    return None


def _biquadrada(p: list[Fraction]) -> tuple[list[tuple[float | None, str]], list[str]]:
    """Raízes de a·x⁴ + b·x² + c, pela troca de x² por y. Sem y real, devolve a lista vazia: as quatro são complexas."""
    a, b, c = p[0], p[2], p[4]
    delta = b * b - 4 * a * c
    passos = [
        f"Só há x^4, x² e número: a equação é biquadrada. Trocando x² por y: {polinomio([a, b, c], 'y')} = 0",
        f"Por Bhaskara: Δ = {par_exato(b)}² - 4·{par_exato(a)}·{par_exato(c)} = {exato(delta)}",
    ]
    if delta < 0:
        return [], [*passos, "Δ negativo: não há y real, então as quatro raízes que faltam são complexas"]
    # y exato (Fraction) quando a raiz de Δ é racional; senão, em decimal.
    certa = raiz_exata(delta)
    if certa is None:
        ys = [y for y, _ in raizes_segundo_grau(a, b, delta)][::-1]
        passos.append(f"y = {numero(ys[0])} ou y = {numero(ys[1])}")
    else:
        ys = sorted({(-b + certa) / (2 * a), (-b - certa) / (2 * a)}, reverse=True)
        passos.append(" ou ".join(f"y = {exato(y)}" for y in ys) + (", duas vezes" if len(ys) == 1 else ""))
    raizes = []
    for y in ys:
        valor = sqrt(abs(y))
        if certa is None:
            dentro, texto = numero(y), numero(valor)
        else:
            dentro, texto = exato(y), raiz_simplificada(abs(y))
        decimal = f", com {texto} = {numero(valor)}" if "√" in texto else ""
        if y < 0:
            i = "i" if texto == "1" else f"({texto})·i" if "/" in texto else f"{texto}·i" if "√" in texto else f"{texto}i"
            novas = [(None, i), (None, f"-{i}")]
            comeco = f"x² = {dentro}, que é negativo e dá raízes complexas"
        else:
            novas = [(valor, texto), (-valor, f"-{texto}")]
            comeco = f"x² = {dentro}"
        passos.append(f"{comeco}: x = {novas[0][1]} ou x = {novas[1][1]}{decimal}")
        raizes += novas * (2 if len(ys) == 1 else 1)
    return raizes, passos


def resolver_raizes(coeficientes: Inteiros) -> Resposta:
    """Acha as raízes racionais, baixa o grau e termina com Bhaskara."""
    original = p = _sem_zeros([Fraction(c) for c in coeficientes])
    if len(p) < 2:
        raise ErroCalculo("Informe um polinômio de grau 1 ou maior, com coeficientes inteiros.")
    raizes: list[tuple[float | None, str]] = []
    passos = [f"P(x) = {polinomio(p)}"]
    while len(p) > 1 and p[-1] == 0:
        raizes.append((0.0, "0"))
        p = p[:-1]
        passos.append(f"Não há termo independente: x = 0 é raiz, e sobra {polinomio(p)}")
    while len(p) > 3:
        r = _raiz_racional(p)
        if r is None:
            break
        raizes.append((para_float(r), exato(r)))
        # Dividir pelo denominador da raiz mantém os coeficientes inteiros, sem mudar as raízes.
        p = [c / r.denominator for c in _briot_ruffini(p, r)[:-1]]
        passos.append(f"Testando as candidatas, x = {exato(r)} é raiz. Por Briot-Ruffini, sobra {polinomio(p)}")
    completo, biquadrada = True, False
    if len(p) == 2:
        r = -p[1] / p[0]
        raizes.append((para_float(r), exato(r)))
        passos.append(f"{polinomio(p)} = 0, então x = {exato(r)}")
    elif len(p) == 3:
        a, b, c = p
        delta = b * b - 4 * a * c
        passos.append(f"Por Bhaskara: Δ = {par_exato(b)}² - 4·{par_exato(a)}·{par_exato(c)} = {exato(delta)}")
        if delta > 0:
            novas = raizes_segundo_grau(a, b, delta)
        elif delta == 0:
            r = -b / (2 * a)
            novas = [(para_float(r), exato(r))] * 2
        else:
            real, imag = -b / (2 * a), sqrt(para_float(-delta)) / para_float(abs(2 * a))
            antes = exato(real) if real else ""
            i = "i" if imag == 1 else f"{numero(imag)}i"
            novas = [(None, f"{antes} + {i}" if antes else i), (None, f"{antes} - {i}" if antes else f"-{i}")]
            passos.append("Δ negativo: as duas raízes que faltam são complexas")
        raizes += novas
        passos.append(f"x = {novas[0][1]} ou x = {novas[1][1]}")
    elif len(p) > 3:
        passos.append(f"Nenhuma das candidatas é raiz de {polinomio(p)}: as raízes que faltam não são racionais")
        completo = False
        if len(p) == 5 and p[1] == p[3] == 0:
            biquadrada = True
            novas, contas = _biquadrada(p)
            raizes += novas
            passos += contas
            completo = bool(novas)
    resultado = "; ".join(f"x{indice(i)} = {t}" for i, (_, t) in enumerate(raizes, 1))
    if completo:
        pass
    elif raizes:
        resultado += f"; As outras {len(p) - 1} raízes {'são complexas' if biquadrada else 'não são racionais'}"
    else:
        resultado = "Não há raízes reais" if biquadrada else "Não há raízes racionais"
    grau = len(original) - 1
    return Resposta(
        materia="matematica",
        titulo="Raízes de um polinômio",
        resultado=resultado,
        formula="Candidatas: divisores do termo independente / divisores do primeiro coeficiente",
        dados={"P(x)": polinomio(original)},
        passos=passos,
        explicacao=(
            f"Um polinômio de grau {grau} tem {grau} {'raiz' if grau == 1 else 'raízes, contando as repetidas e as complexas'}. "
            "Cada raiz encontrada permite dividir o polinômio e baixar o grau em 1."
            + ("" if completo or biquadrada else " Esta calculadora só acha as raízes racionais, as que saem por Bhaskara e as das equações biquadradas (x^4, x² e número).")
        ),
        valores={"raizes": [v for v, _ in raizes if v is not None], "textos": [t for _, t in raizes], "completo": completo},
    )


def resolver_newton(a: Numero, b: Numero, n: Annotated[int, Field(ge=0, le=12)]) -> Resposta:
    """Desenvolve (a·x + b)^n."""
    if not 0 <= n <= 12:
        raise ErroCalculo("O expoente n deve ser um inteiro de 0 a 12.")
    if a == 0:
        raise ErroCalculo("O coeficiente 'a' não pode ser zero: não haveria x.")
    fa, fb = fracao(a), fracao(b)
    base = polinomio([fa, fb])
    coeficientes = [comb(n, k) * fa ** (n - k) * fb**k for k in range(n + 1)]
    termo_x = f"({polinomio([fa, Fraction(0)])})"
    passos = [f"Linha {n} do triângulo de Pascal: {'; '.join(str(comb(n, k)) for k in range(n + 1))}"]
    passos += [
        f"k = {k}: C({n}, {k})·{termo_x}^{n - k}·{par_exato(fb)}^{k} = {soma([(c, potencia('x', n - k))])}"
        for k, c in enumerate(coeficientes)
    ]
    expandido = polinomio(coeficientes)
    return Resposta(
        materia="matematica",
        titulo="Binômio de Newton",
        resultado=f"({base})^{n} = {expandido}",
        formula="Termo geral: T = C(n, k)·(a·x)^(n - k)·b^k, com k de 0 até n",
        dados={"a": exato(fa), "b": exato(fb), "n": str(n)},
        passos=passos,
        explicacao=(
            f"O desenvolvimento tem n + 1 = {n + 1} termo(s). C(n, k) conta de quantas formas se escolhe b em k dos n fatores. "
            f"A soma dos coeficientes é o valor para x = 1: {exato(sum(coeficientes))}."
        ),
        valores={"coeficientes": [para_float(c) for c in coeficientes]},
    )
