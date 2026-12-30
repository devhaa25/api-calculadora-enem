"""Validações usadas por mais de um cálculo."""

from app.comum.modelos import ErroCalculo


def exigir_positivos(**valores: float | None) -> None:
    """Ignora os não informados. O mínimo evita divisões por números quase nulos."""
    for nome, valor in valores.items():
        if valor is not None and valor < 1e-12:
            raise ErroCalculo(f"O valor de '{nome}' deve ser maior que zero.")
