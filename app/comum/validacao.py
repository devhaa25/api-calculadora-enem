"""Validações usadas por mais de um cálculo."""

from app.comum.modelos import ErroCalculo


class ErroDeCampo(ErroCalculo):
    """Erro em um campo. Em `modelo`, o {} é o lugar do nome, que a API troca pelo rótulo da tela (app/comum/rotulos.py)."""

    def __init__(self, nome: str, modelo: str) -> None:
        self.nome, self.modelo = nome, modelo
        super().__init__(modelo.format(nome))


def exigir_positivos(minimo: float = 1e-12, /, **valores: float | None) -> None:
    """Ignora os não informados. O mínimo evita divisões por números quase nulos; em contas simples, ele pode ser menor."""
    for nome, valor in valores.items():
        if valor is None or valor >= minimo:
            continue
        if valor <= 0:
            raise ErroDeCampo(nome, "O valor de '{}' deve ser maior que zero.")
        raise ErroDeCampo(nome, "O valor de '{}' é pequeno demais para este cálculo.")


def sem_sujeira(resultado: float, *parcelas: float) -> float:
    """Devolve 0 quando uma soma ou diferença que deveria ser nula deixa só o arredondamento do computador (10^-16).

    As parcelas dão a escala: 10^-16 é sujeira perto de 25, mas não perto de 10^-15."""
    return 0.0 if abs(resultado) <= 1e-12 * max(map(abs, parcelas)) else resultado
