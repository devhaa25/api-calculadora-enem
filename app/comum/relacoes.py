"""Fórmulas de produto e quociente, como F = k·q₁·q₂/d²: isola a grandeza que falta.

Cada variável entra com um expoente: positivo se está no numerador do lado direito,
negativo se está no denominador ou é a grandeza do lado esquerdo.
"""

from dataclasses import dataclass, field
from math import isfinite, radians, sin, sqrt

from app.comum.formato import numero, par
from app.comum.modelos import ErroCalculo, Resposta


@dataclass
class Var:
    nome: str
    rotulo: str
    simbolo: str
    unidade: str
    expoente: int
    padrao: float | None = None  # com padrão, a variável nunca é a incógnita
    com_sinal: bool = False
    seno: bool = False  # ângulo em graus que entra na conta como seno
    grande: bool = False  # aceita valores até 10^30, e não só até 10^12
    dica: str = ""  # o que fazer se o aluno digitar um valor negativo que não é aceito
    maximo: float | None = None  # maior valor possível, conferido na entrada e no resultado
    erro_maximo: str = "A parte não pode ser maior que o total."


@dataclass
class Relacao:
    materia: str
    grupo: str
    rota: str
    titulo: str
    formula: str
    explicacao: str
    variaveis: list[Var]
    exemplo: dict[str, float]
    constante: tuple[float, str] | None = None
    divide: bool = False  # a constante divide o lado direito, em vez de multiplicar
    instrucao: str = field(default="")


def _com_unidade(valor: float, unidade: str) -> str:
    # 6·10^24 kg: a potência de 10 da unidade multiplica o número.
    return f"{numero(valor)}·{unidade}" if unidade.startswith("10^") else f"{numero(valor)} {unidade}".strip()


def _conferir_maximo(var: Var, valor: float) -> None:
    if var.maximo is not None and valor > var.maximo * (1 + 1e-9):
        raise ErroCalculo(var.erro_maximo)


def _fracao(fatores: list[tuple[str, int]]) -> str:
    """Monta 'a·b² / (c·d)' a partir de pares (texto, expoente)."""

    def lado(sinal: int) -> str:
        textos = []
        for texto, exp in fatores:
            if exp * sinal > 0:
                if abs(exp) == 2:
                    texto = (f"({texto})" if "·" in texto and texto[0] != "(" else texto) + "²"
                textos.append(texto)
        return "·".join(textos)

    cima, baixo = lado(1) or "1", lado(-1)
    if not baixo:
        return cima
    return f"{cima} / ({baixo})" if "·" in baixo else f"{cima} / {baixo}"


def resolver_relacao(rel: Relacao, **dados: float | None) -> Resposta:
    valores = {v.nome: dados.get(v.nome) if dados.get(v.nome) is not None else v.padrao for v in rel.variaveis}
    livres = [v for v in rel.variaveis if v.padrao is None]
    faltam = [v for v in livres if valores[v.nome] is None]
    if len(faltam) != 1:
        nomes = ", ".join(v.rotulo.lower() for v in livres)
        raise ErroCalculo(f"Deixe em branco exatamente 1 destes dados, que será calculado: {nomes}.")
    alvo = faltam[0]

    # Se o alvo está no numerador da equação igualada a 1, os outros fatores são invertidos.
    inverte = -1 if alvo.expoente > 0 else 1
    simbolos, contas, base = [], [], 1.0
    try:
        if rel.constante:
            exp = -inverte if rel.divide else inverte
            base *= rel.constante[0] ** exp
            simbolos.append((rel.constante[1], exp))
            contas.append((rel.constante[1], exp))
        for v in rel.variaveis:
            if v is alvo:
                continue
            x, exp = valores[v.nome], v.expoente * inverte
            if v.seno:
                if not 0 <= x <= 180:
                    raise ErroCalculo("O ângulo deve estar entre 0° e 180°.")
                simbolos.append((f"sen {v.simbolo}", exp))
                contas.append((f"sen {numero(x)}°", exp))
                x = round(sin(radians(x)), 12)
            else:
                if not v.com_sinal and x <= 0:
                    dica = f" {v.dica}" if v.dica and x < 0 else ""
                    raise ErroCalculo(f"O valor de '{v.rotulo.lower()}' deve ser maior que zero.{dica}")
                _conferir_maximo(v, x)
                simbolos.append((v.simbolo, exp))
                contas.append((par(x), exp))
            base *= x**exp
    except ZeroDivisionError:
        raise ErroCalculo("Com um dos valores igual a zero, não é possível calcular o que falta.") from None
    except OverflowError:
        base = float("inf")
    if not isfinite(base):
        raise ErroCalculo("O resultado é grande demais para ser calculado. Confira os valores.")

    raiz = abs(alvo.expoente) == 2
    if base < 0 and (raiz or not alvo.com_sinal) or base == 0 and (raiz and not alvo.com_sinal or alvo.expoente > 0 and not alvo.com_sinal):
        raise ErroCalculo("Os sinais ou valores informados não são compatíveis com a fórmula.")
    achado = (sqrt(base) if raiz else base) + 0.0
    _conferir_maximo(alvo, achado)
    valores[alvo.nome] = achado

    def isolada(fatores: list[tuple[str, int]]) -> str:
        return f"√({_fracao(fatores)})" if raiz else _fracao(fatores)

    resultado = f"{alvo.simbolo} = {_com_unidade(achado, alvo.unidade)}"
    passos = [rel.formula]
    if alvo is not rel.variaveis[0]:
        passos.append(f"Isolando {alvo.simbolo}: {alvo.simbolo} = {isolada(simbolos)}")
    passos.append(f"{alvo.simbolo} = {isolada(contas)} = {_com_unidade(achado, alvo.unidade)}")
    return Resposta(
        materia=rel.materia, titulo=rel.titulo, resultado=resultado, formula=rel.formula,
        dados={v.simbolo: _com_unidade(valores[v.nome], v.unidade) for v in rel.variaveis if v is not alvo},
        passos=passos, explicacao=rel.explicacao, valores=valores,
    )
