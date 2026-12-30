from typing import Annotated, Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.comum.modelos import Numero, Resposta
from app.comum.registro import registrar, registrar_relacoes
from app.fisica import (
    astronomia, basicos, circuitos, energia, movimentos, muv, newton, optica, oscilacoes, relacoes, termologia,
)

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


class EntradaSegundaLei(BaseModel):
    """Informe exatamente 2 dos 3 dados."""

    forca: Numero | None = Field(None, description="Força resultante (N)")
    massa: Numero | None = Field(None, description="Massa (kg)")
    aceleracao: Numero | None = Field(None, description="Aceleração (m/s²)")

    model_config = {"json_schema_extra": {"examples": [{"massa": 5, "aceleracao": 3}]}}


class EntradaBloco(BaseModel):
    massa: Numero = Field(description="Massa (kg)")
    angulo: Numero = Field(0, description="Inclinação do plano em graus; 0 é horizontal")
    forca: Numero = Field(0, description="Força paralela ao plano (N); positiva aponta para cima dele")
    atrito: Numero = Field(0, description="Coeficiente de atrito μ")
    g: Numero = Field(10, description="Gravidade (m/s²)")


class EntradaTrabalho(BaseModel):
    forca: Numero = Field(description="Módulo da força (N)")
    deslocamento: Numero = Field(description="Módulo do deslocamento (m)")
    angulo: Numero = Field(0, description="Ângulo entre força e deslocamento, em graus")
    tempo: Numero | None = Field(None, description="Opcional: tempo (s), para calcular a potência média")


class EntradaEnergiaMecanica(BaseModel):
    """Informe h para achar a velocidade final, ou v para achar a altura final."""

    massa: Numero = Field(description="Massa (kg)")
    v0: Numero = Field(0, description="Velocidade inicial (m/s)")
    h0: Numero = Field(0, description="Altura inicial (m)")
    v: Numero | None = Field(None, description="Velocidade final (m/s)")
    h: Numero | None = Field(None, description="Altura final (m)")
    g: Numero = Field(10, description="Gravidade (m/s²)")

    model_config = {"json_schema_extra": {"examples": [{"massa": 2, "h0": 5, "h": 0}]}}


class EntradaOhm(BaseModel):
    """Informe exatamente 2 dos 4 dados."""

    tensao: Numero | None = Field(None, description="Tensão (V)")
    resistencia: Numero | None = Field(None, description="Resistência (Ω)")
    corrente: Numero | None = Field(None, description="Corrente (A)")
    potencia: Numero | None = Field(None, description="Potência (W)")

    model_config = {"json_schema_extra": {"examples": [{"tensao": 12, "resistencia": 4}]}}


class EntradaResistores(BaseModel):
    resistores: Annotated[list[Numero], Field(min_length=1, max_length=20, examples=[[6, 3]])]
    associacao: Literal["serie", "paralelo"]
    tensao: Numero | None = Field(None, description="Opcional: tensão total (V)")


@rotas.post("/segunda-lei-newton", summary="Força resultante, massa e aceleração")
def calcular_segunda_lei(entrada: EntradaSegundaLei) -> Resposta:
    return newton.resolver_segunda_lei(**entrada.model_dump())


@rotas.post("/bloco", summary="Bloco com atrito em plano horizontal ou inclinado")
def calcular_bloco(entrada: EntradaBloco) -> Resposta:
    return newton.resolver_bloco(**entrada.model_dump())


@rotas.post("/trabalho", summary="Trabalho e potência média")
def calcular_trabalho(entrada: EntradaTrabalho) -> Resposta:
    return energia.resolver_trabalho(**entrada.model_dump())


@rotas.post("/energia-mecanica", summary="Conservação da energia mecânica")
def calcular_energia_mecanica(entrada: EntradaEnergiaMecanica) -> Resposta:
    return energia.resolver_energia_mecanica(**entrada.model_dump())


@rotas.post("/lei-de-ohm", summary="Tensão, resistência, corrente e potência")
def calcular_ohm(entrada: EntradaOhm) -> Resposta:
    return circuitos.resolver_ohm(**entrada.model_dump())


@rotas.post("/resistores", summary="Associação em série ou em paralelo")
def calcular_resistores(entrada: EntradaResistores) -> Resposta:
    return circuitos.resolver_resistores(**entrada.model_dump())


registrar_relacoes(rotas, relacoes.RELACOES)
registrar(rotas, "lancamento", "Lançamento horizontal, oblíquo e vertical", movimentos.resolver_lancamento)
registrar(rotas, "movimento-circular", "Movimento circular uniforme", movimentos.resolver_circular)
registrar(rotas, "colisao", "Colisão unidimensional", movimentos.resolver_colisao)
registrar(rotas, "equilibrio-termico", "Equilíbrio térmico", termologia.resolver_equilibrio)
registrar(rotas, "primeira-lei-termodinamica", "1ª lei da termodinâmica", termologia.resolver_primeira_lei)
registrar(rotas, "maquina-termica", "Rendimento de máquina térmica", termologia.resolver_maquina)
registrar(rotas, "espelhos-e-lentes", "Espelhos esféricos e lentes", optica.resolver_imagem)
registrar(rotas, "refracao", "Refração e reflexão total", optica.resolver_refracao)
registrar(rotas, "encontro-de-moveis", "Encontro de dois móveis", movimentos.resolver_encontro)
registrar(rotas, "periodo-de-oscilacao", "Pêndulo simples e sistema massa-mola", oscilacoes.resolver_mhs)
registrar(rotas, "nivel-sonoro", "Nível sonoro em decibéis", oscilacoes.resolver_nivel_sonoro)
registrar(rotas, "gerador-real", "Gerador elétrico real", circuitos.resolver_gerador)
registrar(rotas, "capacitor", "Carga e energia de um capacitor", circuitos.resolver_capacitor)
registrar(rotas, "associacao-de-capacitores", "Capacitores em série ou em paralelo", circuitos.resolver_capacitores)
registrar(rotas, "notacao-cientifica", "Notação científica e ordem de grandeza", basicos.resolver_notacao)
registrar(rotas, "soma-de-vetores", "Soma e diferença de dois vetores", basicos.resolver_soma_de_vetores)
registrar(rotas, "decomposicao-de-vetor", "Componentes de um vetor", basicos.resolver_decomposicao)
registrar(rotas, "centro-de-massa", "Centro de massa de um sistema de corpos", movimentos.resolver_centro_de_massa)
registrar(rotas, "aceleracao-da-gravidade", "Gravidade e peso em um astro", astronomia.resolver_gravidade)
registrar(rotas, "leis-de-kepler", "3ª lei de Kepler", astronomia.resolver_kepler)
registrar(rotas, "efeito-doppler", "Efeito Doppler", oscilacoes.resolver_doppler)
registrar(rotas, "cordas-e-tubos", "Cordas e tubos sonoros", oscilacoes.resolver_harmonicos)
registrar(rotas, "energia-do-foton", "Energia do fóton e efeito fotoelétrico", oscilacoes.resolver_foton)
