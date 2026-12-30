// Fórmula mostrada acima dos campos, com os valores no lugar das letras.
//
// Sintaxe dos modelos em calculos.json, além da descrita em formula.js:
//   {campo:símbolo}             símbolo enquanto o campo está vazio, valor depois
//   {campo:símbolo|sufixo}      sufixo junto ao valor, como ° ou %
//   {campo:símbolo|sufixo|sep}  lista: cada item com o sufixo, unidos pelo separador
//   {campo:símbolo|sufixo|sep|prefixo}  o mesmo, com algo antes de cada item, como "1 / "
//   {#campo:símbolo}            quantidade de itens da lista
//   {=campo:símbolo}            conjunto: os itens da lista entre chaves, {4, 5, 6}
//   {!variacoes}                fatores dos aumentos e descontos
import { montarFormula } from "./formula.js";
import { lerNumero } from "./numeros.js";
import { ehNome, separarLinhas } from "./variavel.js";

function valido(texto) {
  try {
    lerNumero(texto);
    return true;
  } catch {
    return false;
  }
}

// Negativos, frações e potências ganham parênteses: (-5)², (1/2)·x.
const formatar = (texto) => (/^[\d.,]+$/.test(texto) ? texto : `(${texto})`);
const itens = (texto) => texto.split(/[;\s]+/).map((t) => t.replace(/,$/, "")).filter(valido);

function marca(campo, preenchido, ...conteudo) {
  const el = document.createElement("span");
  el.className = preenchido ? "valor" : "letra";
  el.dataset.campo = campo;
  el.append(...conteudo);
  return el;
}

// Com decimais, a vírgula já está ocupada: {0,5; 1}.
function conjunto(campo, simbolo, texto) {
  const lista = itens(texto);
  const separador = lista.some((v) => v.includes(",")) ? "; " : ", ";
  return ["{", marca(campo, Boolean(lista.length), lista.length ? lista.join(separador) : simbolo), "}"];
}

function variacoes(texto) {
  const lista = itens(texto);
  if (!lista.length) return marca("variacoes", false, "(1 + i₁)·(1 + i₂)·…");
  const fatores = lista.map((v) => (/^[-−–]/.test(v) ? `(1 - ${v.slice(1)}%)` : `(1 + ${v.replace(/^\+/, "")}%)`));
  return marca("variacoes", true, ...montarFormula(fatores.join("·")));
}

// modelo: lista de linhas, ou { campo, opcoes } quando depende de uma escolha.
// entradaDe(campo, símbolo, sufixo), quando existe, põe no lugar da letra o espaço em que se digita.
export function montarModelo(modelo, texto, tipoDe, entradaDe) {
  function trocar(codigo) {
    if (codigo === "!variacoes") return [variacoes(texto("variacoes"))];
    const [referencia, resto = ""] = codigo.split(/:(.*)/s);
    if (referencia[0] === "=") return conjunto(referencia.slice(1), resto, texto(referencia.slice(1)));
    const contar = referencia[0] === "#";
    const campo = contar ? referencia.slice(1) : referencia;
    const [simbolo, sufixo = "", separador = "", prefixo = ""] = resto.split("|");
    const entrada = entradaDe?.(campo, simbolo, sufixo);
    if (entrada) return entrada;
    const digitado = texto(campo).trim();
    // Os números da matriz são digitados nela mesma; aqui aparece só a letra.
    if (tipoDe(campo) === "matriz") return [marca(campo, Boolean(digitado), simbolo)];
    if (tipoDe(campo) === "lista") {
      const lista = itens(digitado);
      if (!lista.length) return [marca(campo, false, ...montarFormula(simbolo, opcoes))];
      return [marca(campo, true, ...montarFormula(contar ? String(lista.length) : lista.map((v) => prefixo + formatar(v) + sufixo).join(separador)))];
    }
    if (digitado && valido(digitado)) return [marca(campo, true, ...montarFormula(formatar(digitado) + sufixo))];
    // O nome que o aluno deu ao valor procurado.
    if (tipoDe(campo) === "numero" && ehNome(digitado)) return [marca(campo, true, digitado)];
    return [marca(campo, false, ...montarFormula(simbolo, opcoes))];
  }
  const opcoes = { indices: true, trocar };
  // Uma opção pode depender de outra escolha, como o termo geral ou a soma, na PA e na PG.
  let linhas = modelo;
  while (!Array.isArray(linhas)) linhas = linhas.opcoes[texto(linhas.campo)];
  return linhas.map((linha) => {
    const p = document.createElement("p");
    // Várias equações na mesma linha: em telas estreitas, a quebra acontece entre elas, e não no meio.
    const equacoes = entradaDe ? separarLinhas(linha) : [linha];
    p.append(...(equacoes.length > 1 ? equacoes.map((e) => {
      const el = document.createElement("span");
      el.className = "equacao-inteira";
      el.append(...montarFormula(e, opcoes));
      return el;
    }) : montarFormula(linha, opcoes)));
    return p;
  });
}
