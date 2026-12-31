// Fórmula que serve de formulário: cada letra é o espaço em que o valor é digitado.
// Usada nos cálculos com "na_formula" em calculos.json.
import { montarModelo } from "./modelo.js";

function criar(tag, propriedades = {}, ...filhos) {
  const el = Object.assign(document.createElement(tag), propriedades);
  el.append(...filhos);
  return el;
}

// "Capital" vira "capital", mas "A e B" fica como está.
const minuscula = (texto) => (/^\p{Lu}\p{Ll}/u.test(texto) ? texto[0].toLowerCase() + texto.slice(1) : texto);

// "Capital (C)" explica a letra C. "b (base)" já começa pela letra: a explicação é o que vem entre parênteses.
function explicar(simbolo, { rotulo, unidade }) {
  const [, nome, extra] = rotulo.match(/^(.*?)(?: \(([^)]*)\))?$/);
  const texto = nome.toLowerCase() === simbolo.toLowerCase() ? extra : minuscula(nome);
  // Palavras como "altura" já se explicam.
  const palavra = /^\p{L}[\p{L}\d ]{3,}$/u.test(simbolo);
  if (!unidade && (palavra || !texto)) return undefined;
  return `: ${texto ?? ""}${unidade ? ` (${unidade})` : ""}`;
}

// Um expoente ou índice na linha de baixo pareceria outro termo: ele fica preso ao que vem antes.
function prenderExpoentes(linha) {
  for (const marca of linha.querySelectorAll("sup, sub")) {
    const antes = marca.previousSibling;
    if (!antes || marca.parentNode.className === "junto") continue;
    const junto = criar("span", { className: "junto" });
    marca.before(junto);
    // De um texto, vai só a última letra ou o parêntese.
    if (antes.nodeType === Node.TEXT_NODE && antes.length > 1) junto.append(antes.splitText(antes.length - 1), marca);
    else junto.append(antes, marca);
  }
}

// Em janelas menores, no computador, a conta só quebra depois do primeiro "=" ou antes de "+", "-" e outros "=".
// Nunca no meio de um termo ou de parênteses. No celular ela não quebra: fica grande, em uma linha, e o aluno arrasta (estilo.css).
function agruparTermos(linha) {
  if (!linha.querySelector("input")) return;
  prenderExpoentes(linha);
  const termos = [];
  const abrir = () => termos.push(criar("span", { className: "termo-inteiro" }));
  let abertos = 0;
  abrir();
  for (const no of [...linha.childNodes]) {
    if (no.nodeType !== Node.TEXT_NODE) {
      termos.at(-1).append(no);
      if (no.className === "junto") abertos += contarParenteses(no.firstChild.nodeType === Node.TEXT_NODE ? no.firstChild.textContent : "");
      continue;
    }
    for (const parte of no.textContent.split(/(?= [+=≈-] )/)) {
      const [sinal] = parte.match(/^ [+=≈-] /) ?? [""];
      const primeiroIgual = sinal === " = " && termos.length === 1;
      if (sinal && !abertos && !primeiroIgual && termos.at(-1).hasChildNodes()) abrir();
      if (primeiroIgual && !abertos) {
        termos.at(-1).append(sinal);
        abrir();
        termos.at(-1).append(parte.slice(sinal.length));
      } else termos.at(-1).append(parte);
      abertos += contarParenteses(parte);
    }
  }
  linha.replaceChildren(...termos.filter((t) => t.textContent || t.querySelector("input")));
}

const contarParenteses = (texto) => (texto.match(/\(/g) ?? []).length - (texto.match(/\)/g) ?? []).length;

// campos: todos os do cálculo; naFormula: os que são digitados na fórmula.
export function criarFormulaPreenchivel(calculo, campos, naFormula) {
  const defDe = (nome) => calculo.campos.find((d) => d.nome === nome);
  const texto = (nome) => campos.find((c) => c.nome === nome).texto();
  const linhas = criar("div", { className: "preencher" });
  const legenda = criar("p", { className: "legenda" });
  const outros = campos.filter((c) => !naFormula.includes(c));
  let desenhada;
  let usados = new Map(); // campos que aparecem na fórmula atual: nome e símbolo
  let copias = []; // letras repetidas: [entrada original, cópia]

  function igualar() {
    for (const [original, copia] of copias) if (copia.value !== original.value) copia.value = original.value;
    for (const entrada of [...naFormula.map((c) => c.entrada), ...copias.map(([, copia]) => copia)]) {
      // A largura sai daqui, em estilo.css.
      entrada.style.setProperty("--letras", (entrada.value || entrada.placeholder).length);
    }
  }

  function copiar(original) {
    const copia = criar("input", { type: "text", autocapitalize: "none", spellcheck: false, tabIndex: -1, placeholder: original.placeholder });
    copia.setAttribute("aria-label", `${original.getAttribute("aria-label")} (repetido)`);
    copia.addEventListener("input", () => {
      original.value = copia.value;
      original.dispatchEvent(new Event("input", { bubbles: true }));
    });
    copias.push([original, copia]);
    return copia;
  }

  for (const { nome, entrada } of naFormula) {
    entrada.setAttribute("aria-label", defDe(nome).rotulo);
    entrada.addEventListener("input", igualar);
  }

  function desenhar() {
    usados = new Map();
    copias = [];
    const novas = montarModelo(calculo.modelo, texto, (nome) => defDe(nome).tipo, (nome, simbolo, sufixo) => {
      const campo = naFormula.find((c) => c.nome === nome);
      if (!campo) return undefined;
      if (usados.has(nome)) return [copiar(campo.entrada), sufixo];
      campo.entrada.placeholder = simbolo.replace("_", "");
      usados.set(nome, campo.entrada.placeholder);
      return [campo.entrada, sufixo];
    });
    for (const p of novas) {
      const equacoes = p.querySelectorAll(".equacao-inteira");
      (equacoes.length ? equacoes : [p]).forEach(agruparTermos);
      p.classList.toggle("uma-equacao", !equacoes.length);
    }
    linhas.replaceChildren(...novas);
    const partes = [...usados].map(([nome, simbolo]) => [simbolo, explicar(simbolo, defDe(nome))]).filter(([, t]) => t);
    legenda.replaceChildren(...partes.flatMap(([simbolo, t], i) => [i ? "; " : "", criar("strong", {}, simbolo), t]));
    legenda.hidden = !partes.length;
  }

  return {
    el: criar("fieldset", { className: "largo" }, criar("legend", {}, "Fórmula"),
      criar("div", { className: "caixa" }, linhas, legenda, ...naFormula.map((c) => c.aviso))),
    atualizar() {
      // Redesenhar tira o cursor do lugar: só quando muda algo fora da fórmula, como a figura escolhida.
      const fora = JSON.stringify(outros.map((c) => c.texto?.()));
      if (fora !== desenhada) {
        desenhada = fora;
        desenhar();
      }
      // O que não está na fórmula atual não é enviado.
      for (const c of naFormula) c.el.hidden = !usados.has(c.nome);
      igualar();
    },
  };
}
