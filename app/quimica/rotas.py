from typing import Annotated

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.comum.modelos import Numero, Resposta
from app.comum.registro import registrar, registrar_relacoes
from app.quimica import (
    atomo, balanceamento, composicao, entalpia, equilibrio_ionico, estequiometria, materiais, nox,
    organica, relacoes, solucoes, transformacoes,
)

rotas = APIRouter(prefix="/quimica", tags=["Química"])


Formula = Annotated[str, Field(min_length=1, max_length=100)]
TextoEquacao = Annotated[str, Field(min_length=1, max_length=300, examples=["H2 + O2 -> H2O"])]


class EntradaBalanceamento(BaseModel):
    equacao: TextoEquacao


class Quantidade(BaseModel):
    substancia: Formula
    quantidade: Numero
    unidade: estequiometria.Unidade = Field(description="g, mol ou L (gás nas CNTP)")


class EntradaEstequiometria(BaseModel):
    """Com dois ou mais reagentes em `conhecidos`, o limitante é identificado."""

    equacao: TextoEquacao
    conhecidos: list[Quantidade] = Field(min_length=1, max_length=12)
    alvo: Formula = Field(description="Substância procurada")
    rendimento: Numero = Field(100, description="Rendimento em %")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "equacao": "H2 + O2 -> H2O",
                    "conhecidos": [{"substancia": "H2", "quantidade": 4, "unidade": "g"}],
                    "alvo": "H2O",
                }
            ]
        }
    }


class EntradaConcentracao(BaseModel):
    """Informe o soluto e exatamente 2 dos outros 3 dados."""

    soluto: Formula
    massa: Numero | None = Field(None, description="Massa do soluto (g)")
    volume: Numero | None = Field(None, description="Volume da solução (L)")
    molaridade: Numero | None = Field(None, description="Concentração em mol/L")

    model_config = {"json_schema_extra": {"examples": [{"soluto": "NaOH", "massa": 20, "volume": 0.5}]}}


class EntradaDiluicao(BaseModel):
    """Informe exatamente 3 dos 4 dados."""

    c1: Numero | None = Field(None, description="Concentração inicial")
    v1: Numero | None = Field(None, description="Volume inicial")
    c2: Numero | None = Field(None, description="Concentração final")
    v2: Numero | None = Field(None, description="Volume final")

    model_config = {"json_schema_extra": {"examples": [{"c1": 2, "v1": 100, "v2": 400}]}}


class EntradaPH(BaseModel):
    """Informe exatamente 1 dado."""

    ph: Numero | None = None
    poh: Numero | None = None
    h: Numero | None = Field(None, description="[H⁺] em mol/L")
    oh: Numero | None = Field(None, description="[OH⁻] em mol/L")

    model_config = {"json_schema_extra": {"examples": [{"h": 0.001}]}}


@rotas.post("/balanceamento", summary="Balanceia uma equação química")
def calcular_balanceamento(entrada: EntradaBalanceamento) -> Resposta:
    return balanceamento.resolver(entrada.equacao)


@rotas.post("/estequiometria", summary="Quantidades em uma reação, com limitante e rendimento")
def calcular_estequiometria(entrada: EntradaEstequiometria) -> Resposta:
    conhecidos = [(q.substancia, q.quantidade, q.unidade) for q in entrada.conhecidos]
    return estequiometria.resolver(entrada.equacao, conhecidos, entrada.alvo, entrada.rendimento)


@rotas.post("/concentracao", summary="Molaridade e concentração comum")
def calcular_concentracao(entrada: EntradaConcentracao) -> Resposta:
    return solucoes.resolver_concentracao(**entrada.model_dump())


@rotas.post("/diluicao", summary="Diluição de soluções")
def calcular_diluicao(entrada: EntradaDiluicao) -> Resposta:
    return solucoes.resolver_diluicao(**entrada.model_dump())


@rotas.post("/ph", summary="pH, pOH e concentrações de H⁺ e OH⁻")
def calcular_ph(entrada: EntradaPH) -> Resposta:
    return solucoes.resolver_ph(**entrada.model_dump())


registrar_relacoes(rotas, relacoes.RELACOES)
registrar(rotas, "nox", "Número de oxidação", nox.resolver)
registrar(rotas, "mistura-de-solucoes", "Mistura de soluções", transformacoes.resolver_mistura)
registrar(rotas, "termoquimica", "Variação de entalpia", transformacoes.resolver_termoquimica)
registrar(rotas, "lei-da-velocidade", "Lei da velocidade", transformacoes.resolver_lei_velocidade)
registrar(rotas, "equilibrio-quimico", "Constante de equilíbrio", transformacoes.resolver_equilibrio)
registrar(rotas, "pilha", "Diferença de potencial de uma pilha", transformacoes.resolver_pilha)
registrar(rotas, "meia-vida", "Meia-vida", transformacoes.resolver_meia_vida)
registrar(rotas, "quantidade-de-materia", "Massa, mol e número de partículas", composicao.resolver_quantidade)
registrar(rotas, "massa-molar", "Massa molar e composição percentual", composicao.resolver_composicao)
registrar(rotas, "formula-minima", "Fórmula mínima e molecular", composicao.resolver_formula_minima)
registrar(rotas, "particulas-do-atomo", "Partículas do átomo", atomo.resolver_particulas)
registrar(rotas, "distribuicao-eletronica", "Distribuição eletrônica", atomo.resolver_distribuicao)
registrar(rotas, "emissoes-radioativas", "Emissões alfa e beta", atomo.resolver_emissoes)
registrar(rotas, "energia-de-ligacao", "Entalpia por energias de ligação", entalpia.resolver_ligacoes)
registrar(rotas, "lei-de-hess", "Lei de Hess", entalpia.resolver_hess)
registrar(rotas, "produto-de-solubilidade", "Produto de solubilidade", equilibrio_ionico.resolver_kps)
registrar(rotas, "constante-de-ionizacao", "Constante de ionização", equilibrio_ionico.resolver_ostwald)
registrar(rotas, "mistura-de-gases", "Pressões parciais em uma mistura gasosa", materiais.resolver_mistura_gasosa)
registrar(rotas, "massa-atomica", "Massa atômica a partir dos isótopos", materiais.resolver_massa_atomica)
registrar(rotas, "formula-ionica", "Fórmula e nome de compostos iônicos", materiais.resolver_formula_ionica)
registrar(rotas, "solubilidade", "Coeficiente de solubilidade", materiais.resolver_solubilidade)
registrar(rotas, "hidrolise-de-sais", "pH de uma solução salina", materiais.resolver_hidrolise)
registrar(rotas, "energia-de-ativacao", "Energia de ativação e catalisador", materiais.resolver_energia_de_ativacao)
registrar(rotas, "compostos-organicos", "Nome e fórmula de compostos orgânicos", organica.resolver_composto)
registrar(rotas, "combustiveis", "Energia e emissão de CO₂ dos combustíveis", organica.resolver_combustiveis)
