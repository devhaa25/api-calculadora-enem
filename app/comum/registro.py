"""Cria rotas a partir de relações ou da assinatura das funções de cálculo."""

from collections.abc import Callable
from inspect import Parameter, signature

from fastapi import APIRouter
from pydantic import BaseModel, Field, create_model

from app.comum.modelos import Numero, NumeroGrande, Resposta
from app.comum.relacoes import Relacao, resolver_relacao


def _publicar(rotas: APIRouter, rota: str, titulo: str, campos: dict, calcular: Callable[..., Resposta]) -> None:
    nome = "Entrada" + "".join(p.capitalize() for p in f"{rotas.prefix.strip('/')}-{rota}".split("-"))
    modelo = create_model(nome, **campos)

    def executar(entrada: BaseModel) -> Resposta:
        return calcular(**entrada.model_dump())

    executar.__annotations__["entrada"] = modelo
    rotas.post(f"/{rota}", summary=titulo, name=rota)(executar)


def registrar(rotas: APIRouter, rota: str, titulo: str, funcao: Callable[..., Resposta]) -> None:
    """Os parâmetros anotados da função viram os campos de entrada."""
    campos = {
        p.name: (p.annotation, ... if p.default is Parameter.empty else p.default)
        for p in signature(funcao).parameters.values()
    }
    _publicar(rotas, rota, titulo, campos, funcao)


def registrar_relacoes(rotas: APIRouter, relacoes: list[Relacao]) -> None:
    for rel in relacoes:
        campos = {
            v.nome: ((NumeroGrande if v.grande else Numero) | None, Field(v.padrao, description=f"{v.rotulo} ({v.unidade})" if v.unidade else v.rotulo))
            for v in rel.variaveis
        }
        _publicar(rotas, rel.rota, rel.titulo, campos, lambda rel=rel, **dados: resolver_relacao(rel, **dados))
