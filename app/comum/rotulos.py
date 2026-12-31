"""Nomes dos campos como aparecem na tela, para as mensagens de erro não mostrarem os nomes internos."""

import json
import re
from functools import lru_cache
from pathlib import Path

CATALOGO = Path(__file__).parent.parent / "web" / "calculos.json"


def _encurtar(rotulo: str) -> str:
    """'Resistência interna (r)' vira 'resistência interna'. Siglas e símbolos, como pH e ΔH, não mudam."""
    texto = re.sub(r"(\s*\([^()]*\))+$", "", rotulo) or rotulo
    primeira = texto.split()[0]
    return texto[0].lower() + texto[1:] if len(primeira) > 2 and primeira[1:].islower() else texto


@lru_cache(maxsize=1)
def _por_rota() -> dict[str, dict[str, str]]:
    rotas = {}
    for materia in json.loads(CATALOGO.read_text(encoding="utf-8")):
        for calculo in materia["calculos"]:
            nomes = rotas[f"/{materia['id']}/{calculo['rota']}"] = {}
            for campo in calculo["campos"]:
                if "nome" in campo:
                    nomes[campo["nome"]] = _encurtar(campo["rotulo"])
                # Um campo que preenche vários dados: em uma tabela, cada um é uma coluna.
                colunas = campo.get("colunas", [])
                for i, nome in enumerate(campo.get("nomes", [])):
                    nomes[nome] = _encurtar(colunas[i]["rotulo"] if i < len(colunas) else campo["rotulo"])
    return rotas


def rotulo(caminho: str, nome: str) -> str:
    """O nome que o aluno vê, ou o próprio nome quando a tela não tem esse campo."""
    return _por_rota().get(caminho, {}).get(nome, nome)
