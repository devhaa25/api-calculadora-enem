from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.comum.modelos import ErroCalculo
from app.comum.rotulos import rotulo
from app.comum.validacao import ErroDeCampo
from app.fisica.rotas import rotas as fisica
from app.genetica.rotas import rotas as genetica
from app.matematica.rotas import rotas as matematica
from app.quimica.rotas import rotas as quimica

app = FastAPI(
    title="Calculadora Ensino Médio",
    description="Cálculos de Matemática, Física, Química e Genética com explicação passo a passo.",
)

# calculos.json cai de cerca de 270 KB para perto de 30 KB, o que faz diferença na internet do celular.
app.add_middleware(GZipMiddleware, minimum_size=1000)

for rotas in (matematica, fisica, quimica, genetica):
    app.include_router(rotas)


@app.exception_handler(ErroCalculo)
def tratar_erro_calculo(pedido: Request, erro: ErroCalculo) -> JSONResponse:
    texto = erro.modelo.format(rotulo(pedido.url.path, erro.nome)) if isinstance(erro, ErroDeCampo) else str(erro)
    return JSONResponse(status_code=422, content={"erro": texto})


@app.exception_handler(ArithmeticError)
def tratar_erro_numerico(_: Request, erro: ArithmeticError) -> JSONResponse:
    """Última proteção contra estouro ou divisão por zero não previstos em um cálculo."""
    return JSONResponse(status_code=422, content={"erro": "Os valores são grandes ou pequenos demais para este cálculo."})


def _motivo(erro: dict) -> str:
    """O que há de errado com um campo, quando dá para dizer melhor do que "inválido"."""
    limite = next((v for k, v in erro.get("ctx", {}).items() if k in ("ge", "le")), None)
    if limite is not None and abs(limite) in (1e12, 1e30):
        expoente = 12 if abs(limite) == 1e12 else 30
        return f" O número deve ficar entre -10^{expoente} e 10^{expoente}."
    return " Use um número inteiro." if erro["type"] == "int_from_float" else ""


@app.exception_handler(RequestValidationError)
def tratar_entrada_invalida(pedido: Request, erro: RequestValidationError) -> JSONResponse:
    # O lugar é ("body", campo, posição na lista…): o aluno reconhece o campo.
    com_campo = [e for e in erro.errors() if len(e["loc"]) > 1 and isinstance(e["loc"][1], str)]
    campos = {rotulo(pedido.url.path, e["loc"][1]) for e in com_campo}
    detalhe = f" Confira: {', '.join(sorted(campos))}." if campos else ""
    motivos = "".join(dict.fromkeys(_motivo(e) for e in com_campo))
    return JSONResponse(status_code=422, content={"erro": f"Dados ausentes ou inválidos.{detalhe}{motivos}"})


class ArquivosDaTela(StaticFiles):
    """Faz o navegador conferir a cada visita se há versão nova, para nunca misturar arquivos novos com antigos.

    Se nada mudou, a resposta é um 304 vazio, e ele usa a cópia que já tem."""

    def file_response(self, *args, **kwargs):
        resposta = super().file_response(*args, **kwargs)
        # Os vídeos são grandes e quase nunca mudam: valem por uma semana sem nova conferência.
        video = Path(resposta.path).parent.name == "videos" if hasattr(resposta, "path") else False
        resposta.headers["Cache-Control"] = "public, max-age=604800" if video else "no-cache"
        return resposta


# Fica por último para não encobrir as rotas da API.
app.mount("/", ArquivosDaTela(directory=Path(__file__).parent / "web", html=True), name="web")
