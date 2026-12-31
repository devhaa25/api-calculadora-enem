"""Estequiometria, com reagente limitante e rendimento."""

from typing import Literal

from app.comum.formato import numero
from app.comum.modelos import ErroCalculo, Resposta
from app.comum.validacao import exigir_positivos
from app.quimica.balanceamento import balancear
from app.quimica.formula import calcular_massa_molar, normalizar

VOLUME_MOLAR = 22.4  # L/mol nas CNTP (0 °C e 1 atm)
Unidade = Literal["g", "mol", "L"]


def resolver(equacao: str, conhecidos: list[tuple[str, float, Unidade]], alvo: str, rendimento: float = 100) -> Resposta:
    """Cada conhecido é (substância, quantidade, unidade). L indica volume de gás nas CNTP."""
    eq = balancear(equacao)
    alvo = normalizar(alvo)
    nomes = [normalizar(s) for s, _, _ in conhecidos]
    for nome in [*nomes, alvo]:
        if nome not in eq.coeficientes:
            raise ErroCalculo(f"A substância '{nome}' não aparece na equação.")
    if not nomes or len(set(nomes)) != len(nomes) or alvo in nomes:
        raise ErroCalculo("Informe a quantidade de ao menos uma substância, sem repetir e sem incluir a procurada.")
    if len(nomes) > 1 and not set(nomes) <= set(eq.reagentes):
        raise ErroCalculo("Para achar o reagente limitante, informe apenas quantidades de reagentes.")
    if not 0 < rendimento <= 100:
        raise ErroCalculo("O rendimento deve ser maior que 0 e no máximo 100%.")
    if rendimento != 100 and not (set(nomes) <= set(eq.reagentes) and alvo in eq.produtos):
        raise ErroCalculo("O rendimento só é aceito no cálculo de um produto a partir de reagentes.")

    passos = [f"Equação balanceada: {eq}"]
    dados = {"equação": str(eq)}
    mols: dict[str, float] = {}
    for nome, (_, quantidade, unidade) in zip(nomes, conhecidos):
        exigir_positivos(**{nome: quantidade})
        dados[nome] = f"{numero(quantidade)} {unidade}"
        if unidade == "mol":
            mols[nome] = quantidade
            continue
        divisor = calcular_massa_molar(nome) if unidade == "g" else VOLUME_MOLAR
        mols[nome] = quantidade / divisor
        conta = "m / M" if unidade == "g" else "V / 22,4 (CNTP)"
        passos.append(f"n({nome}) = {conta} = {numero(quantidade)} / {numero(divisor)} = {numero(mols[nome])} mol")

    coef = eq.coeficientes
    limitante = min(nomes, key=lambda s: mols[s] / coef[s])
    valores: dict = {"coeficientes": coef, "proporcoes": {s: mols[s] / coef[s] for s in nomes}}
    observacao = ""
    if len(nomes) > 1:
        passos += [f"{s}: n / coeficiente = {numero(mols[s])} / {coef[s]} = {numero(mols[s] / coef[s])}" for s in nomes]
        menor = mols[limitante] / coef[limitante]
        # Massas e volumes vêm arredondados: 28 g de N2 e 6 g de H2 são a proporção exata dos livros. Em mol, o número é exato.
        folga = 1e-9 if all(unidade == "mol" for _, _, unidade in conhecidos) else 0.01
        sobras = {s: mols[s] - menor * coef[s] for s in nomes if mols[s] / coef[s] > menor * (1 + folga)}
        if sobras:
            passos.append(f"O menor valor indica o reagente limitante: {limitante}")
            passos += [f"Sobra de {s}: {numero(n)} mol" for s, n in sobras.items()]
            valores["limitante"] = limitante
            observacao = f"; Reagente limitante: {limitante}" + "".join(f"; Sobra de {s} = {numero(q)} mol" for s, q in sobras.items())
        else:
            passos.append("Os valores são praticamente iguais: os reagentes estão na proporção da equação e nenhum sobra.")
            valores["limitante"] = None
        valores["sobras_mol"] = sobras

    n = mols[limitante] * coef[alvo] / coef[limitante]
    passos.append(
        f"Proporção da equação: {coef[limitante]} mol de {limitante} para {coef[alvo]} mol de {alvo}, "
        f"então n({alvo}) = {numero(mols[limitante])}·{coef[alvo]} / {coef[limitante]} = {numero(n)} mol"
    )
    if rendimento != 100:
        dados["rendimento"] = f"{numero(rendimento)}%"
        teorico, n = n, n * rendimento / 100
        passos.append(f"Com rendimento de {numero(rendimento)}%: n = {numero(teorico)}·{numero(rendimento)} / 100 = {numero(n)} mol")
    molar = calcular_massa_molar(alvo)
    massa, volume = n * molar, n * VOLUME_MOLAR
    passos += [
        f"m({alvo}) = n·M = {numero(n)}·{numero(molar)} = {numero(massa)} g",
        f"Se {alvo} for gás, nas CNTP: V = n·22,4 = {numero(volume)} L",
    ]
    return Resposta(
        materia="quimica",
        titulo="Estequiometria",
        resultado=f"m({alvo}) = {numero(massa)} g; n({alvo}) = {numero(n)} mol{observacao}",
        formula="n = m / M; Os coeficientes dão a proporção em mol",
        dados=dados,
        passos=passos,
        explicacao=(
            "Os coeficientes da equação balanceada indicam a proporção em mol, não em gramas. "
            "Por isso se converte para mol, aplica-se a proporção e só então se volta para gramas."
        ),
        valores={**valores, "mol": n, "massa": massa, "volume_cntp": volume},
    )
