"""Modelos compartilhados por todas as matérias."""

from typing import Annotated, Any

from pydantic import BaseModel, Field

# O limite evita estouro numérico em potências e multiplicações.
Numero = Annotated[float, Field(ge=-1e12, le=1e12, allow_inf_nan=False)]


class ErroCalculo(ValueError):
    """Dados que não permitem o cálculo. A mensagem é exibida ao aluno."""


class Resposta(BaseModel):
    """Formato único de resposta das quatro matérias."""

    materia: str
    titulo: str
    resultado: str
    formula: str
    dados: dict[str, str]
    passos: list[str]
    explicacao: str
    # Resultado sem formatação, para a interface montar gráficos e tabelas.
    valores: dict[str, Any]


Lista = Annotated[list[Numero], Field(min_length=1, max_length=20)]
Texto = Annotated[str, Field(min_length=1, max_length=300)]
