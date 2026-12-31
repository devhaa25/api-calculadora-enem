"""Entalpia pelas energias de ligação e pela lei de Hess."""

from fractions import Fraction

from app.comum.formato import numero, par, para_float
from app.comum.modelos import ErroCalculo, Lista, Resposta

n = numero


def classificar(dh: float) -> str:
    """Linha do resultado: libera ou absorve calor."""
    return "Reação exotérmica: libera calor" if dh < 0 else "Reação endotérmica: absorve calor" if dh > 0 else "Sem troca de calor"


def _tipo(dh: float) -> str:
    return "exotérmica: libera calor" if dh < 0 else "endotérmica: absorve calor" if dh > 0 else "sem troca de calor"


def _somar(quantidades: list[float], energias: list[float], nome: str) -> tuple[str, Fraction]:
    if len(quantidades) != len(energias):
        raise ErroCalculo(f"Nas ligações {nome}, informe uma energia para cada quantidade.")
    if any(v <= 0 for v in [*quantidades, *energias]):
        raise ErroCalculo("As quantidades e as energias de ligação devem ser maiores que zero. O sinal é colocado na conta.")
    conta = " + ".join(f"{n(q)}·{n(e)}" for q, e in zip(quantidades, energias))
    return conta, sum(Fraction(str(q)) * Fraction(str(e)) for q, e in zip(quantidades, energias))


def resolver_ligacoes(
    quantidades_rompidas: Lista, energias_rompidas: Lista, quantidades_formadas: Lista, energias_formadas: Lista
) -> Resposta:
    c1, rompidas = _somar(quantidades_rompidas, energias_rompidas, "rompidas")
    c2, formadas = _somar(quantidades_formadas, energias_formadas, "formadas")
    dh = para_float(rompidas - formadas)
    return Resposta(
        materia="quimica", titulo="Entalpia por energias de ligação", resultado=f"ΔH = {n(dh)} kJ; {classificar(dh)}",
        formula="ΔH = ΣE(ligações rompidas) - ΣE(ligações formadas)",
        dados={"ligações rompidas": c1, "ligações formadas": c2},
        passos=[
            f"Energia absorvida para romper as ligações dos reagentes: {c1} = {n(rompidas)} kJ",
            f"Energia liberada ao formar as ligações dos produtos: {c2} = {n(formadas)} kJ",
            f"ΔH = {n(rompidas)} - {n(formadas)} = {n(dh)} kJ",
        ],
        explicacao=(
            f"A reação é {_tipo(dh)}. Romper ligações absorve energia e formar ligações libera. "
            "Conte as ligações pela equação balanceada: em 2 H2O há 4 ligações O-H. Vale para substâncias no estado gasoso."
        ),
        valores={"delta_h": dh, "rompidas": para_float(rompidas), "formadas": para_float(formadas)},
    )


def resolver_hess(entalpias: Lista, fatores: Lista) -> Resposta:
    if len(entalpias) != len(fatores):
        raise ErroCalculo("Informe um fator para cada entalpia, na mesma ordem.")
    if any(f == 0 for f in fatores):
        raise ErroCalculo("O fator não pode ser zero. Use 1 para manter a equação e -1 para inverter.")
    parcelas = [Fraction(str(h)) * Fraction(str(f)) for h, f in zip(entalpias, fatores)]
    dh = para_float(sum(parcelas))

    def ajuste(f: float) -> str:
        acoes = (["invertida"] if f < 0 else []) + ([f"multiplicada por {n(abs(f))}"] if abs(f) != 1 else [])
        return " e ".join(acoes) or "mantida"

    return Resposta(
        materia="quimica", titulo="Lei de Hess", resultado=f"ΔH = {n(dh)} kJ; {classificar(dh)}",
        formula="ΔH = f₁·ΔH₁ + f₂·ΔH₂ + …",
        dados={f"ΔH da equação {i}": f"{n(h)} kJ" for i, h in enumerate(entalpias, 1)},
        passos=[
            *(f"Equação {i} {ajuste(f)}: {par(f)}·{par(h)} = {n(p)} kJ" for i, (h, f, p) in enumerate(zip(entalpias, fatores, parcelas), 1)),
            f"ΔH = {' + '.join(par(p) for p in parcelas)} = {n(dh)} kJ",
        ],
        explicacao=(
            f"A reação global é {_tipo(dh)}. O ΔH depende só dos estados inicial e final, não do caminho. "
            "Ajuste cada equação para que, na soma, sobre só a reação pedida: inverter troca o sinal do ΔH e multiplicar os coeficientes multiplica o ΔH."
        ),
        valores={"delta_h": dh, "parcelas": [para_float(p) for p in parcelas]},
    )
