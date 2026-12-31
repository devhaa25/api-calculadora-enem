from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.comum.modelos import ErroCalculo
from app.fisica.rotas import rotas as fisica
from app.genetica.rotas import rotas as genetica
from app.matematica.rotas import rotas as matematica
from app.quimica.rotas import rotas as quimica

app = FastAPI(
    title="Calculadora Ensino Médio",
    description="Cálculos de Matemática, Física, Química e Genética com explicação passo a passo.",
)

for rotas in (matematica, fisica, quimica, genetica):
    app.include_router(rotas)


@app.exception_handler(ErroCalculo)
def tratar_erro_calculo(_: Request, erro: ErroCalculo) -> JSONResponse:
    return JSONResponse(status_code=422, content={"erro": str(erro)})


@app.exception_handler(ArithmeticError)
def tratar_erro_numerico(_: Request, erro: ArithmeticError) -> JSONResponse:
    """Última proteção contra estouro ou divisão por zero não previstos em um cálculo."""
    return JSONResponse(status_code=422, content={"erro": "Os valores são grandes ou pequenos demais para este cálculo."})


@app.exception_handler(RequestValidationError)
def tratar_entrada_invalida(_: Request, erro: RequestValidationError) -> JSONResponse:
    campos = {str(e["loc"][-1]) for e in erro.errors() if len(e["loc"]) > 1}
    detalhe = f" Confira: {', '.join(sorted(campos))}." if campos else ""
    return JSONResponse(status_code=422, content={"erro": f"Dados ausentes ou inválidos.{detalhe}"})


class ArquivosDaTela(StaticFiles):
    """Faz o navegador conferir a cada visita se há versão nova, para nunca misturar arquivos novos com antigos.

    Se nada mudou, a resposta é um 304 vazio, e ele usa a cópia que já tem."""

    def file_response(self, *args, **kwargs):
        resposta = super().file_response(*args, **kwargs)
        resposta.headers["Cache-Control"] = "no-cache"
        return resposta


# Fica por último para não encobrir as rotas da API.
app.mount("/", ArquivosDaTela(directory=Path(__file__).parent / "web", html=True), name="web")
