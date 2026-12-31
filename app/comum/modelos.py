"""Modelos compartilhados por todas as matérias."""

from typing import Annotated, Any

from pydantic import AfterValidator, BaseModel, Field


def _recusar_minusculo(x: float) -> float:
    if 0 < abs(x) < 1e-60:
        raise ValueError("número pequeno demais")
    return x


# Os limites evitam estouro numérico em potências, multiplicações e divisões.
Numero = Annotated[float, Field(ge=-1e12, le=1e12, allow_inf_nan=False), AfterValidator(_recusar_minusculo)]
# Para grandezas que passam de 10^12 em exercícios comuns: frequência da luz, massa de um astro, número de Avogadro.
NumeroGrande = Annotated[float, Field(ge=-1e30, le=1e30, allow_inf_nan=False), AfterValidator(_recusar_minusculo)]


class ErroCalculo(ValueError):
    """Dados que não permitem o cálculo. A mensagem é exibida ao aluno."""


class Resposta(BaseModel):
    """Formato único de resposta das quatro matérias."""

    materia: str
    titulo: str
    resultado: str
    # Quando o resultado traz π, o mesmo texto em decimal, para a tela oferecer a troca.
    resultado_decimal: str | None = None
    formula: str
    dados: dict[str, str]
    passos: list[str]
    explicacao: str
    # Resultado sem formatação, para a interface montar gráficos e tabelas.
    valores: dict[str, Any]


Lista = Annotated[list[Numero], Field(min_length=1, max_length=20)]
Texto = Annotated[str, Field(min_length=1, max_length=300)]
