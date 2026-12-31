// Arredondamento só na tela: a API devolve os valores com mais algarismos.
const CASAS = 2;
const DECIMAL = /(\d+),(\d{3,})(?:·10\^(-?\d+))?/g;

function arredondarNumero(inteiro, decimais) {
  // Abaixo de 0,1, duas casas apagariam o valor (0,0036 viraria 0): ficam dois algarismos significativos.
  const zeros = decimais.match(/^0*/)[0].length;
  const casas = Number(inteiro) === 0 && zeros > 0 ? zeros + 2 : CASAS;
  if (decimais.length <= casas) return `${inteiro},${decimais}`;
  const corte = 10n ** BigInt(decimais.length - casas);
  const total = String((BigInt(inteiro + decimais) + corte / 2n) / corte).padStart(casas + 1, "0");
  const fim = total.slice(-casas).replace(/0+$/, "");
  return total.slice(0, -casas) + (fim ? `,${fim}` : "");
}

export function arredondar(texto) {
  const novo = texto.replace(DECIMAL, (_, inteiro, decimais, expoente) => {
    const numero = arredondarNumero(inteiro, decimais);
    if (expoente === undefined) return numero;
    // 9,9995·10^-6 chega a 10·10^-6, que se escreve 1·10^-5.
    return numero === "10" && inteiro === "9" ? `1·10^${Number(expoente) + 1}` : `${numero}·10^${expoente}`;
  });
  return { texto: novo, mudou: novo !== texto };
}

// Nos passos, só o valor final é arredondado. Os números usados na conta ficam como estão, para ela fechar.
export function arredondarFim(passo) {
  const partes = passo.match(/^(.*(?: = | ≈ ))((?:R\$ )?[-−]?\d+,\d{3,})(?!\d|\s?(?:[+/√]|·(?!10\^)))([^=≈]*)$/s);
  return partes ? partes[1] + arredondar(partes[2]).texto + partes[3] : passo;
}
