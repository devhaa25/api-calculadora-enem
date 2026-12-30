from typing import Annotated, Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.comum.modelos import Numero, Resposta
from app.comum.registro import registrar
from app.genetica import (
    biotecnologia, cruzamento, descendencia, hardy_weinberg, herancas, interacoes, ligada_ao_sexo, molecular, sangue,
)

rotas = APIRouter(prefix="/genetica", tags=["Genética"])


class EntradaCruzamento(BaseModel):
    genotipo1: str = Field(max_length=20, examples=["Aa"])
    genotipo2: str = Field(max_length=20, examples=["Aa"])


@rotas.post("/cruzamento", summary="Cruzamento mendeliano com quadro de Punnett")
def calcular_cruzamento(entrada: EntradaCruzamento) -> Resposta:
    return cruzamento.resolver(entrada.genotipo1, entrada.genotipo2)


Genotipo = Annotated[str, Field(min_length=1, max_length=20)]


class EntradaSangue(BaseModel):
    """Genótipos ABO: AA, Ai, BB, Bi, AB ou ii. O fator Rh (RR, Rr ou rr) é opcional."""

    mae: Genotipo
    pai: Genotipo
    rh_mae: Genotipo | None = None
    rh_pai: Genotipo | None = None

    model_config = {"json_schema_extra": {"examples": [{"mae": "Ai", "pai": "Bi", "rh_mae": "rr", "rh_pai": "Rr"}]}}


class EntradaLigadaAoSexo(BaseModel):
    mae: Genotipo = Field(examples=["XAXa"])
    pai: Genotipo = Field(examples=["XAY"])
    heranca: Literal["recessiva", "dominante"] = "recessiva"


class EntradaHardyWeinberg(BaseModel):
    """Informe exatamente 1 das 4 frequências, de 0 a 1."""

    p: Numero | None = Field(None, description="Frequência do alelo dominante")
    q: Numero | None = Field(None, description="Frequência do alelo recessivo")
    recessivos: Numero | None = Field(None, description="Frequência de indivíduos aa (q²)")
    dominantes: Numero | None = Field(None, description="Frequência de indivíduos A_ (1 - q²)")
    populacao: int | None = Field(None, ge=1, le=10**11, description="Opcional: número de indivíduos")

    model_config = {"json_schema_extra": {"examples": [{"recessivos": 0.04, "populacao": 1000}]}}


@rotas.post("/tipos-sanguineos", summary="Sistemas ABO e Rh")
def calcular_tipos_sanguineos(entrada: EntradaSangue) -> Resposta:
    return sangue.resolver(**entrada.model_dump())


@rotas.post("/ligada-ao-sexo", summary="Herança ligada ao cromossomo X")
def calcular_ligada_ao_sexo(entrada: EntradaLigadaAoSexo) -> Resposta:
    return ligada_ao_sexo.resolver(**entrada.model_dump())


@rotas.post("/hardy-weinberg", summary="Frequências gênicas e genotípicas em uma população")
def calcular_hardy_weinberg(entrada: EntradaHardyWeinberg) -> Resposta:
    return hardy_weinberg.resolver(**entrada.model_dump())


registrar(rotas, "dominancia-e-letais", "Dominância incompleta, codominância e alelos letais", interacoes.resolver_variacao)
registrar(rotas, "interacao-genica", "Interação gênica", interacoes.resolver_interacao)
registrar(rotas, "ligacao-genica", "Ligação gênica e permutação", interacoes.resolver_ligacao)
registrar(rotas, "mapa-genico", "Mapa gênico", interacoes.resolver_mapa)
registrar(rotas, "gametas", "Tipos de gametas e combinações possíveis", descendencia.resolver_gametas)
registrar(rotas, "descendencia", "Probabilidade na descendência", descendencia.resolver_descendencia)
registrar(rotas, "heranca-quantitativa", "Herança quantitativa: efeito de cada alelo e cruzamento", herancas.resolver_quantitativa)
registrar(rotas, "alelos-multiplos", "Alelos múltiplos: pelagem de coelhos", herancas.resolver_alelos_multiplos)
registrar(rotas, "influenciada-pelo-sexo", "Herança influenciada pelo sexo e restrita ao Y", herancas.resolver_sexo)
registrar(rotas, "sintese-proteica", "Transcrição e tradução", molecular.resolver_sintese)
registrar(rotas, "chargaff", "Regra de Chargaff", molecular.resolver_chargaff)
registrar(rotas, "divisao-celular", "Mitose e meiose", biotecnologia.resolver_divisao)
registrar(rotas, "mutacao-genica", "Efeito de uma mutação na proteína", biotecnologia.resolver_mutacao)
registrar(rotas, "pcr", "Cópias de DNA por PCR", biotecnologia.resolver_pcr)
registrar(rotas, "teste-de-paternidade", "Comparação de bandas de DNA", biotecnologia.resolver_paternidade)
registrar(rotas, "aconselhamento-genetico", "Risco de doença recessiva", biotecnologia.resolver_aconselhamento)
