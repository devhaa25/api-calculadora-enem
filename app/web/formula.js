// Desenha fórmulas escritas em texto: frações empilhadas, expoentes e índices.
//
//   a / b (com espaços)     fração; parênteses em volta de um lado inteiro são retirados
//   x^2, x^(n - 1), x^[..]  expoente
//   1/2 (só números)        fração, mesmo sem espaços; m/s e AB/ab ficam como estão
//   log_[2], x_A            índice, só quando a opção "indices" está ligada
//   {código}                trecho entregue à função "trocar"

const FECHA = { "(": ")", "[": "]", "{": "}" };
const SEPARADOR = /^( [=+±≈⇒⇔→-] |[,;:] | (?:e|ou|com|mais|é|vale|então) |\.(?= |$))/;
const EXPOENTE = /^\^(-?[\p{L}\d]+(?:,\d+)?)/u;
const NUMERICA = /^(\d+(?:,\d+)?)\/(\d+(?:,\d+)?)(?![\d\/])/;
const FRACAO = " / ";

// Posição do fechamento do grupo aberto em i, ou -1 se não houver par.
function fimDoGrupo(texto, i) {
  const pilha = [];
  for (let j = i; j < texto.length; j++) {
    if (FECHA[texto[j]]) pilha.push(FECHA[texto[j]]);
    else if (texto[j] === pilha.at(-1)) {
      pilha.pop();
      if (!pilha.length) return j;
    }
  }
  return -1;
}

// Percorre o texto fora dos grupos. visitar(i) devolve quantos caracteres consumiu.
function percorrer(texto, visitar) {
  for (let i = 0; i < texto.length;) {
    const fim = FECHA[texto[i]] ? fimDoGrupo(texto, i) : -1;
    i = fim > 0 ? fim + 1 : i + (visitar(i) || 1);
  }
}

function elemento(tag, classe, ...filhos) {
  const el = document.createElement(tag);
  if (classe) el.className = classe;
  el.append(...filhos);
  return el;
}

function semParenteses(texto) {
  const inteiro = (texto[0] === "(" || texto[0] === "[") && fimDoGrupo(texto, 0) === texto.length - 1;
  // [X] sozinho é uma concentração, não um agrupamento.
  return inteiro && (texto[0] === "(" || texto.includes("(")) ? texto.slice(1, -1) : texto;
}

export function montarFormula(texto, opcoes = {}) {
  const nos = [];
  let inicio = 0;
  percorrer(texto, (i) => {
    const separador = texto.slice(i).match(SEPARADOR);
    if (!separador) return 0;
    nos.push(...montarTermo(texto.slice(inicio, i), opcoes), separador[0]);
    inicio = i + separador[0].length;
    return separador[0].length;
  });
  nos.push(...montarTermo(texto.slice(inicio), opcoes));
  return nos;
}

function montarTermo(termo, opcoes) {
  let barra = -1;
  percorrer(termo, (i) => {
    if (termo.startsWith(FRACAO, i)) barra = i;
    return 0;
  });
  if (barra < 1) return montarLinha(termo, opcoes);
  const lado = (texto) => montarFormula(semParenteses(texto.trim()), opcoes);
  return [fracao(lado(termo.slice(0, barra)), lado(termo.slice(barra + FRACAO.length)))];
}

// A barra em texto fica invisível, mas é lida por leitores de tela e copiada.
function fracao(cima, baixo) {
  return elemento("span", "fracao", elemento("span", "", ...cima), elemento("span", "so-leitor", FRACAO), elemento("span", "", ...baixo));
}

function montarLinha(texto, opcoes) {
  const nos = [];
  let solto = "";
  const juntar = (...novos) => { nos.push(solto, ...novos); solto = ""; };
  for (let i = 0; i < texto.length;) {
    const c = texto[i];
    const marca = c === "^" || (c === "_" && opcoes.indices);
    const abre = marca ? i + 1 : i;
    const fim = FECHA[texto[abre]] ? fimDoGrupo(texto, abre) : -1;
    const dentro = texto.slice(abre + 1, fim);
    const expoente = c === "^" && texto.slice(i).match(EXPOENTE);
    const numerica = !/[\p{L}\d,/]$/u.test(solto) && texto.slice(i).match(NUMERICA);
    if (numerica) {
      juntar(fracao([numerica[1]], [numerica[2]]));
      i += numerica[0].length;
    } else if (marca && fim > 0) {
      juntar(elemento(c === "^" ? "sup" : "sub", "", ...montarFormula(dentro, opcoes)));
      i = fim + 1;
    } else if (expoente) {
      juntar(elemento("sup", "", expoente[1]));
      i += expoente[0].length;
    } else if (marca && c === "_") {
      juntar(elemento("sub", "", texto[i + 1] ?? ""));
      i += 2;
    } else if (c === "{" && fim > 0 && opcoes.trocar) {
      juntar(...opcoes.trocar(dentro));
      i = fim + 1;
    } else if (fim > 0) {
      juntar(c, ...montarFormula(dentro, opcoes), texto[fim]);
      i = fim + 1;
    } else {
      solto += c;
      i++;
    }
  }
  juntar();
  return nos.filter((no) => no !== "");
}
