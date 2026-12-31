// Leitura e escrita de números no padrão brasileiro.

const SIMPLES = /^[+-]?(\d+([.,]\d*)?|[.,]\d+)(e[+-]?\d+)?$/i;

function simples(texto) {
  if (!SIMPLES.test(texto)) throw new Error("Número inválido. Exemplos: 3, -2,5, 1/2 ou 2*10^-5.");
  return Number(texto.replace(",", "."));
}

export function lerNumero(original) {
  let texto = original.replace(/\s/g, "").replace(/[−–]/g, "-");
  if (/^[+-]?[1-9]\d{0,2}(\.\d{3})+$/.test(texto)) {
    throw new Error(`Escreva ${texto.replaceAll(".", "")} para milhar ou use vírgula para decimal.`);
  }
  // 1.234,5: com vírgula presente, os pontos só podem ser de milhar.
  if (/^[+-]?\d{1,3}(\.\d{3})+,\d+$/.test(texto)) texto = texto.replaceAll(".", "");

  const potencia = texto.match(/^(?:(.+)[*·x×])?10\^\(?([+-]?\d+)\)?$/i);
  if (potencia) return Number(`${simples(potencia[1] ?? "1")}e${potencia[2]}`);

  const partes = texto.split("/");
  if (partes.length === 2) {
    const divisor = simples(partes[1]);
    if (divisor === 0) throw new Error("O denominador não pode ser zero.");
    return simples(partes[0]) / divisor;
  }
  return simples(texto);
}

export function lerLista(texto) {
  // "7, 8, 9" também funciona: a vírgula antes do espaço é descartada.
  const itens = texto.split(/[;\s]+/).map((t) => t.replace(/,$/, "")).filter(Boolean);
  return itens.map(lerNumero);
}

// 1.7e-8 vira 1,7*10^-8, a mesma forma que o aluno digita. Números curtos com muitos zeros também: 9*10^9 e 2*10^-5.
export function escreverNumero(n) {
  const [mantissa, expoente] = n.toExponential().split("e").map(Number);
  const muitosZeros = expoente >= 7 || (n !== 0 && expoente <= -4);
  const texto = muitosZeros && String(mantissa).length <= 5 ? `${mantissa}e${expoente}` : String(n);
  return texto.replace(".", ",").replace(/e\+?(-?\d+)$/, "*10^$1");
}
