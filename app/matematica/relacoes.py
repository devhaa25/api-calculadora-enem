"""Fórmulas da Matemática resolvidas pelo mecanismo comum de relações."""

from app.comum.relacoes import Relacao, Var

RELACOES = [
    Relacao(
        "matematica", "Conhecimentos geométricos", "teorema-de-tales", "Teorema de Tales", "d = b·c / a",
        "Retas paralelas cortadas por duas transversais formam segmentos proporcionais: a / b = c / d. "
        "Os segmentos a e b ficam em uma transversal, e c e d, nas posições correspondentes da outra.",
        [Var("d", "Segmento d", "d", "u", -1), Var("b", "Segmento b", "b", "u", 1),
         Var("c", "Segmento c", "c", "u", 1), Var("a", "Segmento a", "a", "u", -1)],
        {"a": 4, "b": 6, "c": 10},
        instrucao="a e b ficam em uma transversal; c e d, na outra, na mesma ordem. Deixe em branco 1 campo.",
    ),
]
