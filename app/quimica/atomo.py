"""Partículas do átomo, distribuição eletrônica e emissões radioativas."""

import re
from typing import Annotated

from pydantic import Field

from app.comum.modelos import ErroCalculo, Resposta, Texto
from app.quimica.formula import MASSAS

# O arquivo de massas está em ordem de número atômico.
SIMBOLOS = list(MASSAS)
GASES_NOBRES = [2, 10, 18, 36, 54, 86, 118]
CAMADAS = "KLMNOPQ"
CAPACIDADE = {"s": 2, "p": 6, "d": 10, "f": 14}
DIAGRAMA = "1s 2s 2p 3s 3p 4s 3d 4p 5s 4d 5p 6s 4f 5d 6p 7s 5f 6d 7p".split()
# Um elétron do último s passa para o d, que fica semicheio ou cheio.
PROMOCAO = {"Cr", "Cu", "Mo", "Ag", "Au"}
# Outros desvios medidos em laboratório, que o diagrama não prevê.
OUTROS_DESVIOS = {"Nb", "Ru", "Rh", "Pd", "La", "Ce", "Gd", "Pt", "Ac", "Th", "Pa", "U", "Np", "Cm", "Lr"}

Carga = Annotated[int, Field(ge=-4, le=8)]
NumeroDeMassa = Annotated[int, Field(ge=1, le=300)]
Contagem = Annotated[int, Field(ge=0, le=200)]


def identificar(elemento: str) -> tuple[str, int]:
    """Aceita o símbolo (Fe) ou o número atômico (26). Devolve (símbolo, Z)."""
    texto = elemento.strip()
    if re.fullmatch(r"[0-9]{1,3}", texto):
        z = int(texto)
        if not 1 <= z <= len(SIMBOLOS):
            raise ErroCalculo(f"O número atômico deve ficar entre 1 e {len(SIMBOLOS)}.")
        return SIMBOLOS[z - 1], z
    if texto not in MASSAS:
        raise ErroCalculo("Elemento não encontrado. Escreva o símbolo, como Fe, ou o número atômico, como 26.")
    return texto, SIMBOLOS.index(texto) + 1


def _sobrescrito(x: int) -> str:
    return str(x).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))


def escrever_ion(simbolo: str, carga: int) -> str:
    """Fe com carga 2 vira Fe²⁺ e Cl com carga -1 vira Cl⁻."""
    if carga == 0:
        return simbolo
    return simbolo + (_sobrescrito(abs(carga)) if abs(carga) > 1 else "") + ("⁺" if carga > 0 else "⁻")


def _quantos(x: int, singular: str = "elétron", plural: str = "elétrons") -> str:
    return f"{x} {singular if x == 1 else plural}"


def _nuclideo(simbolo: str, massa: int) -> str:
    return f"{simbolo}-{massa}"


def _conferir_massa(simbolo: str, z: int, massa: int) -> None:
    if massa < z:
        raise ErroCalculo(f"O número de massa não pode ser menor que o número de prótons ({z}).")
    # Folga sobre os núcleos já observados: o hidrogênio vai até 7, e o urânio, até cerca de 243.
    if massa > 3 * z + 5:
        raise ErroCalculo(f"Não existe átomo de {simbolo} com número de massa {massa}: seriam nêutrons demais para {_quantos(z, 'próton', 'prótons')}. Confira os valores.")


def _contar_eletrons(simbolo: str, z: int, carga: int) -> tuple[int, str]:
    eletrons = z - carga
    if eletrons < 0:
        raise ErroCalculo(f"{simbolo} tem só {_quantos(z)}: não pode perder {carga}.")
    if carga > 0:
        conta = f"cátion: perdeu {_quantos(carga)}, então elétrons = {z} - {carga} = {eletrons}"
    elif carga < 0:
        conta = f"ânion: ganhou {_quantos(-carga)}, então elétrons = {z} + {-carga} = {eletrons}"
    else:
        conta = f"átomo neutro: elétrons = prótons = {z}"
    return eletrons, conta


def resolver_particulas(
    elemento: Texto, massa: NumeroDeMassa | None = None, neutrons: Contagem | None = None, carga: Carga = 0
) -> Resposta:
    simbolo, z = identificar(elemento)
    if (massa is None) == (neutrons is None):
        raise ErroCalculo("Informe o número de massa ou o número de nêutrons: só um dos dois.")
    dados = {"elemento": f"{simbolo} (Z = {z})"}
    passos = [f"Número atômico de {simbolo}: Z = {z}, então há {z} prótons"]
    _conferir_massa(simbolo, z, z + neutrons if massa is None else massa)
    if neutrons is None:
        neutrons = massa - z
        dados["A"] = str(massa)
        passos.append(f"n = A - Z = {massa} - {z} = {neutrons} nêutrons")
    else:
        massa = z + neutrons
        dados["n"] = str(neutrons)
        passos.append(f"A = Z + n = {z} + {neutrons} = {massa}")
    dados["carga"] = f"{carga:+d}" if carga else "0"
    eletrons, conta = _contar_eletrons(simbolo, z, carga)
    passos.append(conta[0].upper() + conta[1:])
    return Resposta(
        materia="quimica", titulo="Partículas do átomo",
        resultado=(f"Íon: {escrever_ion(simbolo, carga)}; " if carga else "")
        + f"Prótons: Z = {z}; Nêutrons: n = {neutrons}; Elétrons: {eletrons}; Número de massa: A = {massa}",
        formula="A = Z + n; Elétrons = Z - carga", dados=dados, passos=passos,
        explicacao=(
            "O número de prótons (Z) identifica o elemento e nunca muda em uma reação química: só elétrons são ganhos ou perdidos. "
            "Isótopos têm o mesmo Z; isóbaros, o mesmo A; isótonos, o mesmo número de nêutrons; isoeletrônicos, o mesmo número de elétrons."
        ),
        valores={"simbolo": simbolo, "z": z, "a": massa, "neutrons": neutrons, "eletrons": eletrons, "carga": carga},
    )


def _preencher(eletrons: int) -> dict[str, int]:
    """Segue o diagrama de Pauling, sem exceções."""
    subniveis = {}
    for sub in DIAGRAMA:
        if eletrons == 0:
            break
        subniveis[sub] = min(eletrons, CAPACIDADE[sub[1]])
        eletrons -= subniveis[sub]
    return subniveis


def _distribuir_neutro(simbolo: str, z: int) -> dict[str, int]:
    subniveis = _preencher(z)
    if simbolo in PROMOCAO:
        *_, s, d = subniveis  # os dois últimos são ns e (n-1)d; no ouro, há 4f entre eles
        if s[1] != "s":
            s = next(sub for sub in reversed(subniveis) if sub[1] == "s")
        subniveis[s] -= 1
        subniveis[d] += 1
    return subniveis


def _retirar(subniveis: dict[str, int], z: int, quantidade: int) -> dict[str, int]:
    """Tira os elétrons mais externos: maior nível e, nele, maior subnível."""
    restantes = dict(subniveis)
    # Os elétrons além do gás nobre anterior saem antes dos que formam o cerne.
    cerne = _preencher(max((g for g in GASES_NOBRES if g < z), default=0))
    ordem = sorted(subniveis, key=lambda sub: (sub not in cerne, int(sub[0]), "spdf".index(sub[1])), reverse=True)
    for sub in ordem:
        saem = min(quantidade, restantes[sub])
        restantes[sub] -= saem
        quantidade -= saem
    return {sub: n for sub, n in restantes.items() if n}


def _localizar(z: int, subniveis: dict[str, int]) -> tuple[int, int | None, str]:
    """Período, grupo e texto da posição na tabela periódica."""
    periodo = max(int(sub[0]) for sub in subniveis)
    if 57 <= z <= 71 or 89 <= z <= 103:
        return periodo, None, f"{periodo}º período, série dos {'lantanídeos' if z <= 71 else 'actinídeos'}"
    ultimo, n = list(_preencher(z).items())[-1]
    grupo = 18 if z == 2 else n + {"s": 0, "d": 2, "p": 12}[ultimo[1]]
    return periodo, grupo, f"{periodo}º período, grupo {grupo}"


def _escrever(subniveis: dict[str, int]) -> str:
    return " ".join(f"{sub}^{n}" for sub, n in subniveis.items()) or "sem elétrons"


def resolver_distribuicao(elemento: Texto, carga: Carga = 0) -> Resposta:
    simbolo, z = identificar(elemento)
    ion = escrever_ion(simbolo, carga)
    eletrons, conta = _contar_eletrons(simbolo, z, carga)
    neutro = _distribuir_neutro(simbolo, z)
    passos = [f"{simbolo} tem Z = {z}. {conta[0].upper()}{conta[1:]}", f"Ordem de energia (diagrama de Pauling): {' '.join(DIAGRAMA)}"]
    observacao = ""
    if carga < 0:
        limite = next(g for g in GASES_NOBRES if g >= z)
        if eletrons > limite:
            raise ErroCalculo(f"{simbolo} não forma esse ânion: ao ganhar elétrons, ele para na configuração de gás nobre, com {limite}.")
        subniveis = _preencher(eletrons)
        passos.append(f"Os elétrons ganhos continuam o preenchimento: {_escrever(subniveis)}")
    else:
        if simbolo in PROMOCAO:
            passos.append(f"Pelo diagrama puro: {_escrever(_preencher(z))}")
            passos.append(f"Exceção: 1 elétron do último s passa para o d, que fica {'semicheio' if simbolo in ('Cr', 'Mo') else 'cheio'} e mais estável")
            observacao = f" {simbolo} é uma exceção ao diagrama. Se a questão pedir só o diagrama de Pauling, vale a distribuição sem a troca, mostrada nos passos."
        elif simbolo in OUTROS_DESVIOS and carga == 0:
            observacao = f" Para {simbolo}, a distribuição medida em laboratório é um pouco diferente desta, que segue o diagrama, como se faz no ensino médio."
        passos.append(f"Átomo neutro: {_escrever(neutro)}")
        subniveis = _retirar(neutro, z, carga)
        if carga:
            # Só nos metais de transição o último subnível preenchido (d ou f) não está na camada mais externa.
            ressalva = ", e não do último subnível preenchido" if list(_preencher(z))[-1][1] in "df" else ""
            passos.append(f"Os elétrons saem da camada mais externa{ressalva}: {_escrever(subniveis)}")
    camadas = {letra: sum(n for sub, n in subniveis.items() if int(sub[0]) == i) for i, letra in enumerate(CAMADAS, 1)}
    camadas = {letra: n for letra, n in camadas.items() if n}
    valencia = list(camadas)[-1] if camadas else None
    if camadas:
        passos.append("Somando por camada: " + ", ".join(f"{k} = {n}" for k, n in camadas.items()))
        passos.append(f"Camada mais externa: {valencia}, com {_quantos(camadas[valencia])}")
    periodo, grupo, posicao = _localizar(z, neutro)
    passos.append(f"Posição de {simbolo} na tabela periódica: {posicao}")
    return Resposta(
        materia="quimica", titulo="Distribuição eletrônica", resultado=f"{ion}: {_escrever(subniveis)}",
        formula="Elétrons = Z - carga; Máximo por subnível: s = 2, p = 6, d = 10, f = 14",
        dados={"elemento": f"{simbolo} (Z = {z})", "carga": f"{carga:+d}" if carga else "0"}, passos=passos,
        explicacao="Os elétrons ocupam primeiro os subníveis de menor energia, na ordem das diagonais do diagrama de Pauling: por isso o 4s vem antes do 3d." + observacao,
        valores={"simbolo": simbolo, "z": z, "eletrons": eletrons, "subniveis": subniveis, "camadas": camadas, "periodo": periodo, "grupo": grupo},
    )


def resolver_emissoes(
    elemento: Texto, massa: NumeroDeMassa, alfas: Contagem | None = None, betas: Contagem | None = None,
    elemento_final: Texto | None = None, massa_final: NumeroDeMassa | None = None,
) -> Resposta:
    simbolo, z = identificar(elemento)
    _conferir_massa(simbolo, z, massa)
    por_emissoes = alfas is not None or betas is not None
    por_final = elemento_final is not None and massa_final is not None
    if por_emissoes == por_final or por_emissoes and (elemento_final is not None or massa_final is not None):
        raise ErroCalculo("Informe as quantidades de emissões alfa e beta, ou então o elemento final e a massa final.")
    dados = {"inicial": f"{_nuclideo(simbolo, massa)} (Z = {z})"}
    if por_emissoes:
        alfas, betas = alfas or 0, betas or 0
        if alfas == betas == 0:
            raise ErroCalculo("Informe ao menos uma emissão alfa ou beta.")
        dados |= {"emissões α": str(alfas), "emissões β": str(betas)}
        a2, z2 = massa - 4 * alfas, z - 2 * alfas + betas
        passos = [f"A' = A - 4·α = {massa} - 4·{alfas} = {a2}", f"Z' = Z - 2·α + β = {z} - 2·{alfas} + {betas} = {z2}"]
        if not 1 <= z2 <= len(SIMBOLOS) or a2 < z2:
            raise ErroCalculo("Essas emissões não levam a um núcleo possível. Confira as quantidades.")
        final = SIMBOLOS[z2 - 1]
        passos.append(f"O elemento com Z = {z2} é {final}")
        resultado = f"Núcleo final: {_nuclideo(final, a2)}; Z = {z2}; A = {a2}"
    else:
        final, z2 = identificar(elemento_final)
        a2 = massa_final
        if a2 < z2:
            raise ErroCalculo(f"O número de massa final não pode ser menor que o número de prótons ({z2}).")
        dados["final"] = f"{_nuclideo(final, a2)} (Z = {z2})"
        if a2 > massa or (massa - a2) % 4:
            raise ErroCalculo("A massa só diminui de 4 em 4, a cada emissão alfa. Confira os números de massa.")
        alfas = (massa - a2) // 4
        betas = z2 - z + 2 * alfas
        if betas < 0 or alfas == betas == 0:
            raise ErroCalculo("Não é possível ir de um núcleo ao outro só com emissões alfa e beta.")
        passos = [
            f"Só a emissão alfa muda a massa: {massa} = {a2} + 4·α, então α = ({massa} - {a2}) / 4 = {alfas}",
            f"Carga: {z} = {z2} + 2·{alfas} - β, então β = {z2} + {2 * alfas} - {z} = {betas}",
        ]
        resultado = f"{_quantos(alfas, 'emissão', 'emissões')} alfa (α); {_quantos(betas, 'emissão', 'emissões')} beta (β)"
    passos.append(f"Conferindo: A: {massa} = {a2} + 4·{alfas}; Z: {z} = {z2} + 2·{alfas} - {betas}")
    return Resposta(
        materia="quimica", titulo="Emissões alfa e beta", resultado=resultado,
        formula="A = A' + 4·α; Z = Z' + 2·α - β", dados=dados, passos=passos,
        explicacao=(
            "A partícula alfa tem 2 prótons e 2 nêutrons: A diminui 4 e Z diminui 2 (lei de Soddy). Na emissão beta, um nêutron vira próton e um elétron é emitido: "
            "A não muda e Z aumenta 1. A radiação gama é só energia e não altera A nem Z."
        ),
        valores={
            "simbolo": final, "z": z2, "a": a2, "alfas": alfas, "betas": betas,
            "inicial": {"nome": _nuclideo(simbolo, massa), "z": z, "a": massa}, "final": {"nome": _nuclideo(final, a2), "z": z2, "a": a2},
        },
    )
