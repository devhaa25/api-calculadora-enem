from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.comum.modelos import Numero, Resposta
from app.fisica import muv

rotas = APIRouter(prefix="/fisica", tags=["Física"])


class EntradaMUV(BaseModel):
    """Informe exatamente 3 das 5 grandezas."""

    v0: Numero | None = Field(None, description="Velocidade inicial")
    v: Numero | None = Field(None, description="Velocidade final")
    a: Numero | None = Field(None, description="Aceleração (m/s²)")
    t: Numero | None = Field(None, description="Tempo (s)")
    d: Numero | None = Field(None, description="Deslocamento ΔS (m)")
    velocidade_em_kmh: bool = Field(False, description="Se verdadeiro, v0 e v estão em km/h")

    model_config = {"json_schema_extra": {"examples": [{"v0": 0, "a": 4, "t": 5}]}}


@rotas.post("/muv", summary="Movimento uniformemente variado")
def calcular_muv(entrada: EntradaMUV) -> Resposta:
    return muv.resolver(**entrada.model_dump())
