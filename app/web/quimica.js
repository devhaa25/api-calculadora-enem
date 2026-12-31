// Escreve C3H8 como C₃H₈ nas respostas de Química. A API e os campos continuam com os números normais, como se digita.
const ELEMENTOS = ("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe"
  + " Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U").split(" ");
// Os símbolos de duas letras vêm antes, para Co não ser lido como C e o.
const ELEMENTO = `(?:${[...ELEMENTOS].sort((a, b) => b.length - a.length).join("|")})`;
// A água de hidratação vem depois de um ponto e de um número: CuSO4·5H2O.
// Só vale a palavra inteira feita de símbolos, números e parênteses: "V2" em outra palavra e "x2" ficam como estão.
const FORMULA = new RegExp(`(?:(?<![\\p{L}\\d_^.,/])|(?<=·\\d+))(?:${ELEMENTO}\\d*|\\((?:${ELEMENTO}\\d*)+\\)\\d*)+(?![\\p{L}\\d'])`, "gu");

export const subscrever = (texto) => texto.replace(FORMULA, (formula) => formula.replace(/\d/g, (d) => "₀₁₂₃₄₅₆₇₈₉"[d]));

// As substâncias de uma equação, na ordem, sem os coeficientes. Vazio enquanto faltar um dos lados.
export function substancias(equacao) {
  const lados = equacao.split(/<=>|<->|⇌|->|→|=/).map((lado) => lado.split("+").map((s) => s.trim().replace(/^\d+\s*(?=[A-Z([])/, "")).filter(Boolean));
  return lados.length === 2 && lados.every((lado) => lado.length) ? lados.flat() : [];
}

// Nos textos de um desenho pronto.
export function subscreverTextos(el) {
  const caminho = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  while (caminho.nextNode()) {
    const novo = subscrever(caminho.currentNode.data);
    if (novo !== caminho.currentNode.data) caminho.currentNode.data = novo;
  }
  return el;
}

// Nos textos de uma resposta da API; os valores, usados nas contas dos desenhos, não mudam.
export function subscreverResposta(resposta) {
  const { resultado, formula, passos, explicacao, dados } = resposta;
  return {
    ...resposta, resultado: subscrever(resultado), formula: subscrever(formula), passos: passos.map(subscrever), explicacao: subscrever(explicacao),
    dados: Object.fromEntries(Object.entries(dados).map(([nome, valor]) => [subscrever(nome), subscrever(valor)])),
  };
}
