"""Compostos de carbono: nome, fórmula e grupo funcional; comparação de combustíveis."""

from typing import Annotated, Literal

from pydantic import Field

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Numero, Resposta, Texto
from app.quimica.formula import calcular_massa_molar, contar_atomos, normalizar

n = numero
PREFIXOS = ["met", "et", "prop", "but", "pent", "hex", "hept", "oct", "non", "dec"]

# função: (nome, fórmula geral, mínimo de carbonos, H a mais que 2·n, outros átomos, característica)
FUNCOES = {
    "alcano": ("Alcano", "CₙH₂ₙ₊₂", 1, 2, "", "só ligações simples entre carbonos"),
    "alceno": ("Alceno", "CₙH₂ₙ", 2, 0, "", "uma ligação dupla entre carbonos"),
    "alcino": ("Alcino", "CₙH₂ₙ₋₂", 2, -2, "", "uma ligação tripla entre carbonos"),
    "cicloalcano": ("Cicloalcano", "CₙH₂ₙ", 3, 0, "", "cadeia fechada, só com ligações simples"),
    "alcool": ("Álcool", "CₙH₂ₙ₊₂O", 1, 2, "O", "hidroxila (-OH) em carbono saturado"),
    "aldeido": ("Aldeído", "CₙH₂ₙO", 1, 0, "O", "carbonila na ponta da cadeia (-CHO)"),
    "cetona": ("Cetona", "CₙH₂ₙO", 3, 0, "O", "carbonila (C=O) entre dois carbonos"),
    "acido": ("Ácido carboxílico", "CₙH₂ₙO₂", 1, 0, "O2", "carboxila (-COOH)"),
    "amina": ("Amina primária", "CₙH₂ₙ₊₃N", 1, 3, "N", "nitrogênio ligado à cadeia (-NH2)"),
    "amida": ("Amida", "CₙH₂ₙ₊₁NO", 1, 1, "NO", "nitrogênio ligado à carbonila (-CONH2)"),
}
COMUNS = {
    "metano": "principal componente do gás natural e do biogás", "propano": "um dos gases do botijão (GLP)",
    "butano": "um dos gases do botijão (GLP)", "eteno": "hormônio que amadurece frutos e matéria-prima do polietileno",
    "etino": "acetileno, usado em maçaricos", "metanol": "álcool muito tóxico, usado na produção de biodiesel",
    "etanol": "álcool comum, combustível obtido pela fermentação da cana", "metanal": "formaldeído; dissolvido em água, é o formol",
    "propanona": "acetona", "ácido metanoico": "ácido fórmico, das formigas", "ácido etanoico": "ácido acético, do vinagre",
}


def _nome(funcao: str, c: int) -> str:
    raiz = PREFIXOS[c - 1]
    # A posição só é escrita quando existe mais de uma possibilidade.
    match funcao:
        case "alcano":
            return raiz + "ano"
        case "cicloalcano":
            # Hífen antes de h e de vogal igual: ciclo-hexano, ciclo-octano.
            return f"ciclo{'-' if raiz[0] in 'ho' else ''}{raiz}ano"
        case "alceno" | "alcino":
            fim = "eno" if funcao == "alceno" else "ino"
            return raiz + fim if c < 4 else f"{raiz}-1-{fim}"
        case "alcool":
            return raiz + "anol" if c < 3 else f"{raiz}an-1-ol"
        case "aldeido":
            return raiz + "anal"
        case "cetona":
            return raiz + "anona" if c < 5 else f"{raiz}an-2-ona"
        case "acido":
            return f"ácido {raiz}anoico"
        case "amina":
            return raiz + "anamina" if c < 3 else f"{raiz}an-1-amina"
        case _:
            return raiz + "anamida"


def _cadeia(funcao: str, c: int) -> str:
    """Fórmula estrutural condensada, como CH3-CH2-OH."""
    def saturada(k: int) -> list[str]:
        return ["CH3", *["CH2"] * (k - 1)] if k else []

    match funcao:
        case "alcano":
            partes = ["CH4"] if c == 1 else [*saturada(c - 1), "CH3"]
        case "alceno":
            return "CH2=CH2" if c == 2 else "-".join(["CH2=CH", *saturada(c - 2)[::-1]])
        case "alcino":
            return "CH≡CH" if c == 2 else "-".join(["CH≡C", *saturada(c - 2)[::-1]])
        case "cicloalcano":
            return f"anel com {c} grupos CH2"
        case "alcool" | "amina":
            partes = [*saturada(c), "OH" if funcao == "alcool" else "NH2"]
        case "cetona":
            partes = ["CH3", "CO", *saturada(c - 2)[::-1]]
        case _:
            grupo = {"aldeido": "CHO", "acido": "COOH", "amida": "CONH2"}[funcao]
            if c == 1:
                return f"H-{grupo}"
            partes = [*saturada(c - 1), grupo]
    return "-".join(partes)


def resolver_composto(
    funcao: Literal["alcano", "alceno", "alcino", "cicloalcano", "alcool", "aldeido", "cetona", "acido", "amina", "amida"],
    carbonos: Annotated[int, Field(ge=1, le=10)],
) -> Resposta:
    classe, geral, minimo, extra, outros, grupo = FUNCOES[funcao]
    if carbonos < minimo:
        raise ErroCalculo(f"{classe} precisa de pelo menos {minimo} carbonos.")
    hidrogenios = 2 * carbonos + extra
    formula = f"C{carbonos if carbonos > 1 else ''}H{hidrogenios}{outros}"
    nome, molar = _nome(funcao, carbonos), calcular_massa_molar(formula)
    conta = f"2·{carbonos}" + (f" {'+' if extra > 0 else '-'} {abs(extra)}" if extra else "")
    passos = [
        f"{classe}: {grupo}",
        f"Hidrogênios: {conta} = {hidrogenios}; fórmula molecular {formula}",
        f"Nome: “{PREFIXOS[carbonos - 1]}” indica {carbonos} carbono{'s' if carbonos > 1 else ''}, e a terminação indica a função: {nome}",
        f"Estrutura: {_cadeia(funcao, carbonos)}",
        f"Massa molar: {n(molar)} g/mol",
    ]
    if nome in COMUNS:
        passos.append(f"No cotidiano: {COMUNS[nome]}")
    return Resposta(
        materia="quimica", titulo=f"{classe} com {carbonos} carbono{'s' if carbonos > 1 else ''}", resultado=f"Nome: {nome}; Fórmula: {formula}",
        formula=f"{classe}: {geral}", dados={"função": classe, "carbonos": str(carbonos)}, passos=passos,
        explicacao=(
            "O nome tem três partes: o prefixo conta os carbonos, o meio mostra as ligações (an, en ou in) e o final mostra a função. "
            "Aqui a cadeia não tem ramificações, e o grupo fica na ponta (na cetona, no carbono 2). Compostos com a mesma fórmula molecular e estruturas diferentes são isômeros."
        ),
        valores={"nome": nome, "formula": formula, "massa_molar": molar, "estrutura": _cadeia(funcao, carbonos)},
    )


def resolver_combustiveis(
    formula1: Texto, entalpia1: Numero, formula2: Texto | None = None, entalpia2: Numero | None = None
) -> Resposta:
    """Entalpias de combustão em kJ/mol, com ou sem o sinal negativo."""
    if (formula2 is None) != (entalpia2 is None):
        raise ErroCalculo("Para comparar, informe a fórmula e a entalpia do segundo combustível.")
    co2 = calcular_massa_molar("CO2")
    dados, passos, achados = {}, [], []
    for formula, entalpia in [(formula1, entalpia1)] + ([(formula2, entalpia2)] if formula2 is not None else []):
        atomos, nome = contar_atomos(formula), normalizar(formula)
        if set(atomos) - set("CHO") or not set(atomos) & set("CH"):
            raise ErroCalculo("Use combustíveis formados por C, H e O, como CH4, C2H6O ou H2.")
        if atomos.get("O", 0) >= 2 * atomos.get("C", 0) + atomos.get("H", 0) / 2:
            raise ErroCalculo(f"{nome} não é combustível: não reage com o O2 em uma combustão. Use CH4, C2H6O ou H2, por exemplo.")
        if abs(entalpia) < 1e-6:
            raise ErroCalculo("A entalpia de combustão deve ser diferente de zero.")
        molar, energia, carbonos = calcular_massa_molar(formula), abs(entalpia), atomos.get("C", 0)
        por_grama, emissao = energia / molar, 1000 * carbonos * co2 / energia
        dados[nome] = f"{n(energia)} kJ/mol"
        passos += [
            f"{nome}, energia por grama: {n(energia)} / {n(molar)} = {n(por_grama)} kJ/g",
            f"{nome}, CO2 por mol: {carbonos}·{n(co2)} = {n(carbonos * co2)} g; por 1000 kJ: {n(carbonos * co2)}·1000 / {n(energia)} = {n(emissao)} g",
        ]
        achados.append({"formula": nome, "energia_por_grama": por_grama, "co2_por_mj": emissao})
    resultado = "; ".join(f"{a['formula']}: {n(a['energia_por_grama'])} kJ/g e {n(a['co2_por_mj'])} g de CO2 por 1000 kJ" for a in achados)
    if len(achados) == 2:
        for chave, texto, melhor in (("energia_por_grama", "Mais energia por grama", max), ("co2_por_mj", "Menos CO2 para a mesma energia", min)):
            x, y = (a[chave] for a in achados)
            passos.append(f"{texto}: " + ("praticamente iguais" if abs(x - y) <= 0.01 * max(x, y) else melhor(achados, key=lambda a: a[chave])["formula"]))
            resultado += f"; {passos[-1]}"
    return Resposta(
        materia="quimica", titulo="Comparação de combustíveis", resultado=resultado,
        formula="Energia por grama = |ΔH| / M; CO2 por energia = nº de C·M(CO2) / |ΔH|", dados=dados, passos=passos,
        explicacao=(
            "A combustão completa de cada mol libera um mol de CO2 por carbono. Para a mesma energia, quem emite menos CO2 contribui menos para o efeito estufa. "
            "Nos biocombustíveis, parte desse CO2 foi retirada do ar pela planta. A entalpia de combustão é negativa; aqui se usa o módulo."
        ),
        valores={"combustiveis": achados},
    )
