"""Relação de Euler."""

from typing import Annotated

from pydantic import Field

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Resposta

n = numero
Contagem = Annotated[int, Field(ge=1, le=10**6)]


def resolver_euler(vertices: Contagem | None = None, arestas: Contagem | None = None, faces: Contagem | None = None) -> Resposta:
    if [vertices, arestas, faces].count(None) != 1:
        raise ErroCalculo("Informe exatamente 2 destes 3 dados: vértices, arestas e faces.")
    dados = {k: str(v) for k, v in {"V": vertices, "A": arestas, "F": faces}.items() if v is not None}
    if vertices is None:
        vertices = 2 + arestas - faces
        resultado, conta = f"V = {vertices}", f"V = 2 + A - F = 2 + {arestas} - {faces} = {vertices}"
    elif arestas is None:
        arestas = vertices + faces - 2
        resultado, conta = f"A = {arestas}", f"A = V + F - 2 = {vertices} + {faces} - 2 = {arestas}"
    else:
        faces = 2 + arestas - vertices
        resultado, conta = f"F = {faces}", f"F = 2 + A - V = 2 + {arestas} - {vertices} = {faces}"
    # Cada face tem 3 arestas ou mais, e de cada vértice saem 3 ou mais.
    if vertices < 4 or faces < 4 or 2 * arestas < 3 * max(vertices, faces):
        raise ErroCalculo("Não existe poliedro convexo com esses números. Confira os dados.")
    soma = 360 * (vertices - 2)
    return Resposta(
        materia="matematica", titulo="Relação de Euler", resultado=resultado, formula="V - A + F = 2", dados=dados,
        passos=[conta, f"Soma dos ângulos de todas as faces: 360°·(V - 2) = 360°·({vertices} - 2) = {n(soma)}°"],
        explicacao="Vale para todo poliedro convexo. Para contar as arestas, some os lados de todas as faces e divida por 2, porque cada aresta pertence a duas faces.",
        valores={"vertices": vertices, "arestas": arestas, "faces": faces, "soma_dos_angulos": soma},
    )
