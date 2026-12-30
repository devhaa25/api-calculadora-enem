// Nome que o aluno dá ao valor procurado: x, A, oi, dias. A API não o conhece;
// a troca do símbolo pelo nome é feita na resposta, antes de mostrá-la.

export const ehNome = (texto) => /^\p{L}[\p{L}\d]{0,11}$/u.test(texto.trim());

const escapar = (texto) => texto.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

// "5 m" e "5 W/(m·°C)" trazem unidades: depois de número e espaço, m não é a massa.
function ehUnidade(antes) {
  const espaco = antes.lastIndexOf(" ");
  return espaco > 0 && /\d/.test(antes[espaco - 1]);
}

// "a", "e" e "o" também são palavras: só contam como símbolo se não vier outra palavra depois.
const ehPalavra = (simbolo, depois) => /^[aeo]$/i.test(simbolo) && /^ [\p{L}\d]/u.test(depois);

// trocas: { símbolo: nome }. Todas são feitas de uma vez, para uma não alterar o resultado da outra.
export function renomear(texto, trocas) {
  const simbolos = Object.keys(trocas).sort((a, b) => b.length - a.length);
  if (!simbolos.length) return texto;
  const busca = new RegExp(`(?<![\\p{L}\\d°_])(?:${simbolos.map(escapar).join("|")})(?![\\p{L}\\d₀-₉_'⁺⁻])`, "gu");
  return texto.replace(busca, (simbolo, posicao) => {
    const depois = texto.slice(posicao + simbolo.length);
    return ehUnidade(texto.slice(0, posicao)) || ehPalavra(simbolo, depois) ? simbolo : trocas[simbolo];
  });
}

// nomeados: [{ simbolos, nome }]. A fórmula geral continua com os símbolos de sempre.
export function nomearResposta(resposta, nomeados) {
  if (!nomeados.length) return resposta;
  const trocas = Object.fromEntries(nomeados.flatMap(({ simbolos, nome }) => simbolos.map((s) => [s, nome])));
  const passos = resposta.passos.map((p) => renomear(p, trocas));
  let resultado = renomear(resposta.resultado, trocas);
  // Alguns resultados não citam o valor procurado; nesse caso, ele vem do passo em que foi calculado.
  for (const { nome } of nomeados.toReversed()) {
    const atribuicao = new RegExp(`(?:^|[:,] |então )${nome} = (.+)`, "u");
    if (atribuicao.test(resultado) || new RegExp(`(?:; | e | ou )${nome} = `, "u").test(resultado)) continue;
    const passo = passos.map((p) => p.match(atribuicao)?.[1]).find(Boolean);
    if (passo) resultado = `${nome} = ${passo.split(" = ").at(-1)}; ${resultado}`;
  }
  return { ...resposta, passos, resultado };
}

// Corta em cada "; " que esteja fora de parênteses, colchetes e chaves: (2; 3) e {1; 2} ficam inteiros.
export function separarLinhas(texto) {
  const linhas = [""];
  let nivel = 0;
  for (let i = 0; i < texto.length; i++) {
    if ("([{".includes(texto[i])) nivel++;
    else if (")]}".includes(texto[i])) nivel = Math.max(0, nivel - 1);
    if (!nivel && texto.startsWith("; ", i)) {
      linhas.push("");
      i++;
    } else linhas[linhas.length - 1] += texto[i];
  }
  return linhas;
}
