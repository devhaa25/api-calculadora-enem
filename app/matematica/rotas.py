from typing import Annotated

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.comum.modelos import Numero, Resposta
from app.matematica import estatistica, exponencial_log, primeiro_grau, progressoes, segundo_grau, triangulos

rotas = APIRouter(prefix="/matematica", tags=["Matemática"])


class EntradaPrimeiroGrau(BaseModel):
    a: Numero
    b: Numero
    x: Numero | None = Field(None, description="Opcional: ponto em que se quer f(x)")


class EntradaSegundoGrau(BaseModel):
    a: Numero
    b: Numero
    c: Numero


@rotas.post("/segundo-grau", summary="Resolve ax² + bx + c = 0")
def calcular_segundo_grau(entrada: EntradaSegundoGrau) -> Resposta:
    return segundo_grau.resolver(entrada.a, entrada.b, entrada.c)


class EntradaProgressao(BaseModel):
    """Informe exatamente 3 dos 4 dados: a1, an, n e a razão."""

    a1: Numero | None = Field(None, description="Primeiro termo")
    an: Numero | None = Field(None, description="Último termo (n-ésimo)")
    n: int | None = Field(None, ge=1, le=1_000_000, description="Número de termos")


class EntradaPA(EntradaProgressao):
    r: Numero | None = Field(None, description="Razão")

    model_config = {"json_schema_extra": {"examples": [{"a1": 2, "r": 3, "n": 10}]}}


class EntradaPG(EntradaProgressao):
    q: Numero | None = Field(None, description="Razão")

    model_config = {"json_schema_extra": {"examples": [{"a1": 3, "q": 2, "n": 5}]}}


@rotas.post("/primeiro-grau", summary="Analisa f(x) = ax + b")
def calcular_primeiro_grau(entrada: EntradaPrimeiroGrau) -> Resposta:
    return primeiro_grau.resolver(entrada.a, entrada.b, entrada.x)


@rotas.post("/pa", summary="Progressão aritmética")
def calcular_pa(entrada: EntradaPA) -> Resposta:
    return progressoes.resolver_pa(**entrada.model_dump())


@rotas.post("/pg", summary="Progressão geométrica")
def calcular_pg(entrada: EntradaPG) -> Resposta:
    return progressoes.resolver_pg(**entrada.model_dump())


class EntradaLogaritmo(BaseModel):
    logaritmando: Numero
    base: Numero = 10


class EntradaExponencial(BaseModel):
    """Equação a·b^x = c."""

    a: Numero = 1
    b: Numero
    c: Numero


class EntradaTrianguloRetangulo(BaseModel):
    """Informe exatamente 2 dos 4 dados."""

    oposto: Numero | None = Field(None, description="Cateto oposto ao ângulo")
    adjacente: Numero | None = Field(None, description="Cateto adjacente ao ângulo")
    hipotenusa: Numero | None = None
    angulo: Numero | None = Field(None, description="Ângulo agudo em graus")

    model_config = {"json_schema_extra": {"examples": [{"hipotenusa": 10, "angulo": 30}]}}


class EntradaCossenos(BaseModel):
    """Informe a e b com o lado c ou com o ângulo C entre eles."""

    a: Numero
    b: Numero
    c: Numero | None = None
    angulo_c: Numero | None = Field(None, description="Ângulo em graus")

    model_config = {"json_schema_extra": {"examples": [{"a": 5, "b": 8, "angulo_c": 60}]}}


class EntradaSenos(BaseModel):
    a: Numero
    angulo_a: Numero = Field(description="Ângulo oposto ao lado a, em graus")
    angulo_b: Numero = Field(description="Outro ângulo, em graus")


class EntradaEstatistica(BaseModel):
    valores: Annotated[list[Numero], Field(min_length=1, max_length=1000, examples=[[7, 8, 8, 9]])]


@rotas.post("/logaritmo", summary="Logaritmo em qualquer base")
def calcular_logaritmo(entrada: EntradaLogaritmo) -> Resposta:
    return exponencial_log.resolver_logaritmo(entrada.logaritmando, entrada.base)


@rotas.post("/exponencial", summary="Resolve a·b^x = c")
def calcular_exponencial(entrada: EntradaExponencial) -> Resposta:
    return exponencial_log.resolver_exponencial(entrada.a, entrada.b, entrada.c)


@rotas.post("/triangulo-retangulo", summary="Seno, cosseno, tangente e Pitágoras")
def calcular_triangulo_retangulo(entrada: EntradaTrianguloRetangulo) -> Resposta:
    return triangulos.resolver_retangulo(**entrada.model_dump())


@rotas.post("/lei-dos-cossenos", summary="Triângulo com 3 lados, ou 2 lados e o ângulo entre eles")
def calcular_cossenos(entrada: EntradaCossenos) -> Resposta:
    return triangulos.resolver_cossenos(**entrada.model_dump())


@rotas.post("/lei-dos-senos", summary="Triângulo com 1 lado, o ângulo oposto e outro ângulo")
def calcular_senos(entrada: EntradaSenos) -> Resposta:
    return triangulos.resolver_senos(**entrada.model_dump())


@rotas.post("/estatistica", summary="Média, mediana, moda e desvio padrão")
def calcular_estatistica(entrada: EntradaEstatistica) -> Resposta:
    return estatistica.resolver(entrada.valores)
