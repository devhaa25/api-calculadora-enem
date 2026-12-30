from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.comum.modelos import Resposta
from app.quimica import massa_molar

rotas = APIRouter(prefix="/quimica", tags=["Química"])


class EntradaMassaMolar(BaseModel):
    formula: str = Field(min_length=1, max_length=100, examples=["Ca(OH)2"])


@rotas.post("/massa-molar", summary="Massa molar de uma substância")
def calcular_massa_molar(entrada: EntradaMassaMolar) -> Resposta:
    return massa_molar.resolver(entrada.formula)
