from typing import Annotated, Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.comum.modelos import ErroCalculo, Numero, Resposta
from app.comum.registro import registrar, registrar_relacoes
from app.matematica import (
    analitica,
    aritmetica,
    combinatoria,
    complexos,
    conjuntos,
    estatistica,
    eventos,
    exponencial_log,
    figuras,
    financeira,
    funcao_racional,
    geometria,
    inequacoes,
    matrizes,
    poligonos,
    polinomios,
    primeiro_grau,
    progressoes,
    proporcao,
    relacoes,
    segundo_grau,
    triangulos,
    trigonometria,
)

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


@rotas.post("/primeiro-grau", summary="Analisa f(x) = ax + b")
def calcular_primeiro_grau(entrada: EntradaPrimeiroGrau) -> Resposta:
    return primeiro_grau.resolver(entrada.a, entrada.b, entrada.x)


class EntradaLogaritmo(BaseModel):
    logaritmando: Numero
    base: Numero = 10


class EntradaExponencial(BaseModel):
    """Equação a·b^x = c."""

    a: Numero = 1
    b: Numero
    c: Numero


class EntradaTrianguloRetangulo(BaseModel):
    """Com `modo`, 2 dos valores da fórmula escolhida; sem ele, 2 dos 7 valores."""

    modo: Literal["hipotenusa", "seno", "cosseno", "tangente", "metricas"] | None = None
    a: Numero | None = Field(None, description="Cateto oposto a θ")
    b: Numero | None = Field(None, description="Cateto adjacente a θ")
    h: Numero | None = Field(None, description="Hipotenusa")
    angulo: Numero | None = Field(None, description="Ângulo agudo θ, em graus")
    altura: Numero | None = Field(None, description="Altura relativa à hipotenusa")
    m: Numero | None = Field(None, description="Projeção do cateto a sobre a hipotenusa")
    n: Numero | None = Field(None, description="Projeção do cateto b sobre a hipotenusa")


class EntradaCossenos(BaseModel):
    """Informe a e b com o lado c ou com o ângulo C entre eles."""

    a: Numero
    b: Numero
    c: Numero | None = None
    angulo_c: Numero | None = Field(None, description="Ângulo em graus")

    model_config = {"json_schema_extra": {"examples": [{"a": 5, "b": 8, "angulo_c": 60}]}}


class EntradaSenos(BaseModel):
    """Informe 3 dos 6 valores, com pelo menos um lado e um ângulo."""

    a: Numero | None = None
    b: Numero | None = None
    c: Numero | None = None
    angulo_a: Numero | None = Field(None, description="Ângulo em frente ao lado a, em graus")
    angulo_b: Numero | None = Field(None, description="Ângulo em frente ao lado b, em graus")
    angulo_c: Numero | None = Field(None, description="Ângulo em frente ao lado c, em graus")


@rotas.post("/logaritmo", summary="Logaritmo em qualquer base")
def calcular_logaritmo(entrada: EntradaLogaritmo) -> Resposta:
    return exponencial_log.resolver_logaritmo(entrada.logaritmando, entrada.base)


@rotas.post("/exponencial", summary="Resolve a·b^x = c")
def calcular_exponencial(entrada: EntradaExponencial) -> Resposta:
    return exponencial_log.resolver_exponencial(entrada.a, entrada.b, entrada.c)


@rotas.post("/triangulo-retangulo", summary="Pitágoras, seno, cosseno, tangente e relações métricas")
def calcular_triangulo_retangulo(entrada: EntradaTrianguloRetangulo) -> Resposta:
    return triangulos.resolver_retangulo(**entrada.model_dump())


@rotas.post("/lei-dos-cossenos", summary="Triângulo com 3 lados, ou 2 lados e o ângulo entre eles")
def calcular_cossenos(entrada: EntradaCossenos) -> Resposta:
    return triangulos.resolver_cossenos(**entrada.model_dump())


@rotas.post("/lei-dos-senos", summary="Triângulo com 3 dos 6 valores")
def calcular_senos(entrada: EntradaSenos) -> Resposta:
    return triangulos.resolver_senos(**entrada.model_dump())


class EntradaContagem(BaseModel):
    tipo: Literal["permutacao", "arranjo", "combinacao"]
    n: int = Field(description="Total de elementos")
    p: int | None = Field(None, description="Elementos escolhidos (arranjo e combinação)")
    repeticoes: Annotated[list[int], Field(max_length=50)] | None = Field(
        None, description="Permutação: quantas vezes cada elemento repetido aparece"
    )

    model_config = {"json_schema_extra": {"examples": [{"tipo": "combinacao", "n": 10, "p": 3}]}}


class EntradaBinomial(BaseModel):
    n: int = Field(description="Número de tentativas")
    k: int = Field(description="Número de sucessos")
    p: Numero = Field(description="Probabilidade de sucesso, de 0 a 1")


class EntradaJuros(BaseModel):
    """Informe exatamente 3 dos 4 valores."""

    regime: Literal["simples", "compostos"]
    capital: Numero | None = None
    taxa: Numero | None = Field(None, description="Taxa em % por período")
    tempo: Numero | None = Field(None, description="Número de períodos")
    montante: Numero | None = None

    model_config = {
        "json_schema_extra": {"examples": [{"regime": "compostos", "capital": 1000, "taxa": 2, "tempo": 12}]}
    }


class EntradaVariacoes(BaseModel):
    valor: Numero
    variacoes: Annotated[list[Numero], Field(min_length=1, max_length=50, description="Em %; descontos são negativos")]


LinhasMatriz = Annotated[
    list[Annotated[list[Numero], Field(min_length=1, max_length=5)]],
    Field(min_length=1, max_length=5, examples=[[[1, 2], [3, 4]]]),
]


class EntradaDeterminante(BaseModel):
    matriz: LinhasMatriz


class EntradaMatrizes(BaseModel):
    operacao: Literal["soma", "subtracao", "multiplicacao"]
    a: LinhasMatriz
    b: LinhasMatriz


class EntradaSistema(BaseModel):
    coeficientes: LinhasMatriz
    termos: Annotated[list[Numero], Field(min_length=1, max_length=5, examples=[[5, 11]])]


class EntradaFiguraPlana(BaseModel):
    """As medidas necessárias dependem da figura."""

    figura: Literal["quadrado", "retangulo", "triangulo", "trapezio", "losango", "hexagono", "circulo", "poligono"]
    lado: Numero | None = None
    base: Numero | None = Field(None, description="Base, ou base maior do trapézio")
    base_menor: Numero | None = None
    altura: Numero | None = None
    diagonal_maior: Numero | None = None
    diagonal_menor: Numero | None = None
    raio: Numero | None = None
    n: int | None = Field(None, ge=3, le=1000, description="Número de lados do polígono regular")

    model_config = {"json_schema_extra": {"examples": [{"figura": "circulo", "raio": 5}]}}


class EntradaSolido(BaseModel):
    """As medidas necessárias dependem do sólido."""

    figura: Literal["cubo", "paralelepipedo", "cilindro", "cone", "piramide", "esfera", "prisma_triangular", "prisma_hexagonal", "tronco_de_cone", "euler"]
    lado: Numero | None = Field(None, description="Aresta do cubo ou lado da base da pirâmide ou do prisma")
    comprimento: Numero | None = None
    largura: Numero | None = None
    raio: Numero | None = None
    raio_menor: Numero | None = Field(None, description="Raio menor do tronco de cone")
    altura: Numero | None = None
    vertices: figuras.Contagem | None = Field(None, description="Relação de Euler: 2 dos 3 valores")
    arestas: figuras.Contagem | None = None
    faces: figuras.Contagem | None = None

    model_config = {"json_schema_extra": {"examples": [{"figura": "cilindro", "raio": 3, "altura": 10}]}}


class EntradaDoisPontos(BaseModel):
    xa: Numero
    ya: Numero
    xb: Numero
    yb: Numero


@rotas.post("/combinatoria", summary="Permutação, arranjo e combinação")
def calcular_contagem(entrada: EntradaContagem) -> Resposta:
    return combinatoria.resolver_contagem(**entrada.model_dump())


@rotas.post("/probabilidade-binomial", summary="Chance de k sucessos em n tentativas")
def calcular_binomial(entrada: EntradaBinomial) -> Resposta:
    return combinatoria.resolver_binomial(entrada.n, entrada.k, entrada.p)


@rotas.post("/juros", summary="Juros simples e compostos")
def calcular_juros(entrada: EntradaJuros) -> Resposta:
    return financeira.resolver_juros(**entrada.model_dump())


@rotas.post("/variacoes-percentuais", summary="Aumentos e descontos sucessivos")
def calcular_variacoes(entrada: EntradaVariacoes) -> Resposta:
    return financeira.resolver_variacoes(entrada.valor, entrada.variacoes)


@rotas.post("/determinante", summary="Determinante e matriz inversa")
def calcular_determinante(entrada: EntradaDeterminante) -> Resposta:
    return matrizes.resolver_determinante(entrada.matriz)


@rotas.post("/matrizes", summary="Soma, subtração e multiplicação de matrizes")
def calcular_matrizes(entrada: EntradaMatrizes) -> Resposta:
    return matrizes.resolver_operacao(entrada.operacao, entrada.a, entrada.b)


@rotas.post("/sistema-linear", summary="Sistema 2×2 ou 3×3 pela regra de Cramer")
def calcular_sistema(entrada: EntradaSistema) -> Resposta:
    return matrizes.resolver_sistema(entrada.coeficientes, entrada.termos)


@rotas.post("/geometria-plana", summary="Área e perímetro")
def calcular_figura_plana(entrada: EntradaFiguraPlana) -> Resposta:
    if entrada.figura == "poligono":
        if entrada.n is None:
            raise ErroCalculo("Informe o número de lados do polígono.")
        return poligonos.resolver_poligono(entrada.n, entrada.lado)
    return geometria.resolver_figura(geometria.PLANAS, **entrada.model_dump(exclude={"n"}))


@rotas.post("/geometria-espacial", summary="Volume e área total")
def calcular_solido(entrada: EntradaSolido) -> Resposta:
    contagens = {"vertices", "arestas", "faces"}
    if entrada.figura == "euler":
        return figuras.resolver_euler(**entrada.model_dump(include=contagens))
    return geometria.resolver_figura(geometria.ESPACIAIS, **entrada.model_dump(exclude=contagens))


@rotas.post("/geometria-analitica", summary="Distância, ponto médio e reta por dois pontos")
def calcular_dois_pontos(entrada: EntradaDoisPontos) -> Resposta:
    return geometria.resolver_dois_pontos(entrada.xa, entrada.ya, entrada.xb, entrada.yb)


registrar_relacoes(rotas, relacoes.RELACOES)
for rota, titulo, funcao in [
    ("divisores", "Fatoração, divisores e números primos", aritmetica.resolver_divisores),
    ("progressoes", "Progressão aritmética (PA) ou geométrica (PG)", progressoes.resolver),
    ("divisao-proporcional", "Divisão em partes proporcionais", proporcao.resolver_divisao_proporcional),
    ("estatistica", "Média, mediana, moda e desvio, com frequências ou pesos", estatistica.resolver),
    ("funcao-racional", "Domínio, assíntotas e zero", funcao_racional.resolver),
    ("reta-por-um-ponto", "Reta paralela e perpendicular por um ponto", analitica.resolver_reta_por_ponto),
    ("mmc-mdc", "MDC e MMC por fatoração", aritmetica.resolver_mmc_mdc),
    ("regra-de-tres", "Regra de três simples ou composta", aritmetica.resolver_regra_de_tres),
    ("conjuntos", "Operações com conjuntos e diagrama de Venn", conjuntos.resolver),
    ("inequacao-primeiro-grau", "Resolve a·x + b > 0 e semelhantes", inequacoes.resolver_primeiro_grau),
    ("inequacao-segundo-grau", "Resolve a·x² + b·x + c > 0 e semelhantes", inequacoes.resolver_segundo_grau),
    ("equacao-modular", "Resolve |a·x + b| = c", inequacoes.resolver_modular),
    ("ciclo-trigonometrico", "Seno, cosseno e tangente de qualquer ângulo", trigonometria.resolver_ciclo),
    ("funcao-trigonometrica", "Período, imagem e amplitude", trigonometria.resolver_funcao),
    ("setor-circular", "Área e comprimento do arco", poligonos.resolver_setor),
    ("distancia-ponto-reta", "Distância de um ponto a uma reta", analitica.resolver_ponto_reta),
    ("posicao-de-retas", "Retas paralelas, concorrentes ou perpendiculares", analitica.resolver_retas),
    ("circunferencia", "Equação, centro e raio", analitica.resolver_circunferencia),
    ("conicas", "Elipse, hipérbole e parábola", analitica.resolver_conica),
    ("probabilidade-de-eventos", "Simples, união, eventos independentes e condicional", eventos.resolver),
    ("binomio-de-newton", "Desenvolve (a·x + b)^n", polinomios.resolver_newton),
    ("divisao-de-polinomios", "Método da chave e Briot-Ruffini", polinomios.resolver_divisao),
    ("raizes-de-polinomio", "Raízes racionais e Bhaskara", polinomios.resolver_raizes),
    ("numeros-complexos", "Soma, subtração, multiplicação e divisão", complexos.resolver_operacao),
    ("forma-trigonometrica", "Módulo e argumento de um número complexo", complexos.resolver_trigonometrica),
]:
    registrar(rotas, rota, titulo, funcao)
