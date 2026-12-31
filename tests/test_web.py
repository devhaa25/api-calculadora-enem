"""Garante que a interface e a API descrevam os mesmos cálculos."""

import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)
MATERIAS = json.loads((Path(__file__).parent.parent / "app/web/calculos.json").read_text(encoding="utf-8"))
CALCULOS = {f"/{m['id']}/{c['rota']}": c for m in MATERIAS for c in m["calculos"]}
ESPEC = app.openapi()


def opcoes_de(campo):
    """As da lista e as que ficam em botões ao lado dela."""
    return {valor for valor, _ in campo["opcoes"] + campo.get("botoes", [])}


def folhas(no, escolhas=()):
    """Percorre opções aninhadas (tipo e, dentro dele, termo ou soma) até o que cada combinação guarda."""
    if isinstance(no, dict) and "opcoes" in no:
        return [f for opcao, dentro in no["opcoes"].items() for f in folhas(dentro, (*escolhas, (no["campo"], opcao)))]
    return [(dict(escolhas), no)]


def nomes(campo):
    """O sistema linear preenche dois dados da API em um só campo."""
    return campo.get("nomes") or [campo["nome"]]


@pytest.mark.parametrize("arquivo", ["/", "/app.js", "/numeros.js", "/modelo.js", "/formula.js", "/grades.js", "/lista.js", "/proporcao.js", "/variavel.js", "/divisao.js", "/preencher.js", "/conjuntos.js", "/arredondar.js", "/estatistica.js", "/variacoes.js", "/tema.js", "/tabela.js", "/sumario.js", "/icone.svg", "/quimica.js", "/animacao.js", "/ciclo.js", "/explorar.js", "/polinomio.js", "/funcoes.js", "/plano.js", "/svg.js", "/graficos_fisica.js", "/graficos_quimica.js", "/graficos_genetica.js", "/estilo.css", "/calculos.json", "/docs"])
def test_arquivos_servidos(arquivo):
    assert cliente.get(arquivo).status_code == 200


def test_todas_as_rotas_estao_na_interface():
    assert set(CALCULOS) == set(ESPEC["paths"])


@pytest.mark.parametrize("rota", CALCULOS)
def test_campos_e_exemplo(rota):
    ref = ESPEC["paths"][rota]["post"]["requestBody"]["content"]["application/json"]["schema"]["$ref"]
    esquema = ESPEC["components"]["schemas"][ref.split("/")[-1]]
    campos = CALCULOS[rota]["campos"]
    assert {n for c in campos for n in nomes(c)} == set(esquema["properties"])
    assert {n for c in campos if c["obrigatorio"] for n in nomes(c) if n not in c.get("opcionais", [])} == set(esquema.get("required", []))
    for campo in campos:
        if "padrao" in campo:
            assert esquema["properties"][campo["nome"]]["default"] == campo["padrao"]
    r = cliente.post(rota, json=CALCULOS[rota]["exemplo"])
    assert r.status_code == 200, r.text


def test_formula_preenchivel():
    """Em cada opção, todo número pedido ao aluno tem um espaço na fórmula."""
    for rota, calculo in CALCULOS.items():
        if "na_formula" not in calculo:
            continue
        numericos = [c for c in calculo["campos"] if c["tipo"] == "numero"]
        combinacoes = folhas(calculo["modelo"])
        for escolhas, linhas in combinacoes:
            na_formula = set(re.findall(r"\{(\w+):", " ".join(linhas))) & {c["nome"] for c in numericos}
            # Com mais de uma escolha, a própria fórmula decide quais campos aparecem.
            if len(escolhas) < 2:
                assert na_formula == {
                    c["nome"] for c in numericos
                    if "quando" not in c or c["quando"]["campo"] not in escolhas or escolhas[c["quando"]["campo"]] in c["quando"]["valores"]
                }, (rota, escolhas)


def test_exemplos_por_opcao():
    for rota, calculo in CALCULOS.items():
        for escolhas, exemplo in folhas(calculo.get("exemplos", {"opcoes": {}, "campo": ""})):
            assert {campo: exemplo[campo] for campo in escolhas} == escolhas, rota
            assert cliente.post(rota, json=exemplo).status_code == 200, rota


def test_introducoes_e_listas():
    for rota, calculo in CALCULOS.items():
        por_opcao = calculo.get("por_opcao")
        if por_opcao:
            escolha = next(c for c in calculo["campos"] if c["nome"] == por_opcao["campo"])
            assert set(por_opcao["opcoes"]) <= opcoes_de(escolha), rota
        assert calculo.get("formato", "simples") == "simples", rota
        for termo, texto in calculo.get("introducao", []):
            assert termo.strip() and texto.strip(), rota
        for campo in calculo["campos"]:
            if campo["tipo"] == "polinomio":
                assert campo["graus"]["minimo"] <= campo["graus"]["inicial"] <= campo["graus"]["maximo"], rota
                assert campo["graus"]["minimo"] <= len(calculo["exemplo"][campo["nome"]]) - 1 <= campo["graus"]["maximo"], rota
            if "itens" in campo:
                assert campo["tipo"] == "lista" and set(campo["itens"]) == {"minimo", "maximo", "nome"}, rota
                limites = campo["itens"]
                assert limites["minimo"] <= len(calculo["exemplo"][campo["nome"]]) <= limites["maximo"], rota


@pytest.mark.parametrize("rota", [r for r, c in CALCULOS.items() if "modelo" in c])
def test_modelo_da_formula(rota):
    calculo = CALCULOS[rota]
    campos = {c["nome"]: c for c in calculo["campos"] if "nome" in c}
    modelo = calculo["modelo"]
    if isinstance(modelo, dict):
        assert set(modelo["opcoes"]) == opcoes_de(campos[modelo["campo"]])
    linhas = [linha for _, folha in folhas(modelo) for linha in folha]
    # O expoente vindo de um campo precisa de parênteses: 2^({n:n}), e não 2^{n:n}.
    assert not re.search(r"\^\{", " ".join(linhas))
    codigos = re.findall(r"\{([^{}]+)\}", " ".join(linhas))
    usados = {c.split(":")[0].lstrip("#=") for c in codigos if c[0] != "!"}
    # Estes campos não têm um texto que a tela possa colocar na fórmula.
    assert usados <= {n for n, c in campos.items() if c["tipo"] not in ("marcar", "quantidades")}
    if not any(c[0] == "!" for c in codigos):
        # Todo número pedido ao aluno aparece em alguma parte da fórmula.
        assert usados >= {n for n, c in campos.items() if c["tipo"] in ("numero", "lista", "matriz")}


def test_nomes_curtos_correspondem_a_grupos():
    for materia in MATERIAS:
        curtos = materia.get("nomes_curtos", {})
        grupos = {c["grupo"] for c in materia["calculos"]}
        assert curtos.keys() <= grupos
        no_menu = [curtos.get(g, g) for g in grupos]
        assert len(set(no_menu)) == len(no_menu)


def test_navegador_confere_se_ha_versao_nova():
    for arquivo in ("/", "/app.js", "/estilo.css", "/calculos.json"):
        r = cliente.get(arquivo)
        assert r.headers["cache-control"] == "no-cache", arquivo
        # Sem mudança, a resposta vem vazia.
        repetida = cliente.get(arquivo, headers={"If-None-Match": r.headers["etag"]})
        assert repetida.status_code == 304 and repetida.headers["cache-control"] == "no-cache", arquivo


def test_toda_area_tem_cor():
    estilo = (Path(__file__).parent.parent / "app/web/estilo.css").read_text(encoding="utf-8")
    for materia in MATERIAS:
        assert f'#areas a[href^="#{materia["id"]}/"] {{ background: #' in estilo


def test_arquivos_grandes_vao_comprimidos():
    r = cliente.get("/calculos.json", headers={"Accept-Encoding": "gzip"})
    assert r.headers["content-encoding"] == "gzip"
    assert r.json() == MATERIAS


@pytest.mark.parametrize("rota", [r for r, c in CALCULOS.items() if "animacao" in c])
def test_animacoes(rota):
    calculo = CALCULOS[rota]
    animacao = calculo["animacao"]
    # A descrição conta o vídeo para quem não pode vê-lo.
    assert len(animacao["descricao"]) > 80
    if "quando" in animacao:
        campo = next(c for c in calculo["campos"] if c.get("nome") == animacao["quando"]["campo"])
        assert set(animacao["quando"]["valores"]) <= {v for v, _ in campo["opcoes"]}
    for tema in ("claro", "escuro"):
        r = cliente.get(f"/videos/{animacao['arquivo']}-{tema}.mp4", headers={"Accept-Encoding": "gzip"})
        assert r.headers["content-type"] == "video/mp4" and "content-encoding" not in r.headers
        assert "max-age" in r.headers["cache-control"]
        assert len(r.content) < 300_000 and r.content[4:8] == b"ftyp"
        # O celular pede o vídeo em partes.
        parte = cliente.get(f"/videos/{animacao['arquivo']}-{tema}.mp4", headers={"Range": "bytes=0-99"})
        assert parte.status_code == 206 and len(parte.content) == 100
        assert cliente.get(f"/videos/{animacao['arquivo']}-{tema}.webp").status_code == 200
