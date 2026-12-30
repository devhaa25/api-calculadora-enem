from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.comum.modelos import Resposta
from app.genetica import cruzamento

rotas = APIRouter(prefix="/genetica", tags=["Genética"])


class EntradaCruzamento(BaseModel):
    genotipo1: str = Field(max_length=20, examples=["Aa"])
    genotipo2: str = Field(max_length=20, examples=["Aa"])


@rotas.post("/cruzamento", summary="Cruzamento mendeliano com quadro de Punnett")
def calcular_cruzamento(entrada: EntradaCruzamento) -> Resposta:
    return cruzamento.resolver(entrada.genotipo1, entrada.genotipo2)
