from fastapi import APIRouter
from pydantic import BaseModel

from app.comum.modelos import Numero, Resposta
from app.matematica import segundo_grau

rotas = APIRouter(prefix="/matematica", tags=["Matemática"])


class EntradaSegundoGrau(BaseModel):
    a: Numero
    b: Numero
    c: Numero


@rotas.post("/segundo-grau", summary="Resolve ax² + bx + c = 0")
def calcular_segundo_grau(entrada: EntradaSegundoGrau) -> Resposta:
    return segundo_grau.resolver(entrada.a, entrada.b, entrada.c)
