// Divisão proporcional: a + b + c = total e a / n₁ = b / n₂ = c / n₃, preenchidas na própria fórmula.
import { escreverNumero, lerNumero } from "./numeros.js";
import { ehNome } from "./variavel.js";

const LETRAS = "abcdef";
const INDICES = "₁₂₃₄₅₆";
const MINIMO = 2;
let contador = 0;

function criar(tag, propriedades = {}, ...filhos) {
  const el = Object.assign(document.createElement(tag), propriedades);
  el.append(...filhos);
  return el;
}

const fracao = (cima, baixo) => criar("span", { className: "fracao" }, criar("span", {}, cima), criar("span", {}, baixo));
const intercalar = (itens, texto) => itens.flatMap((item, i) => (i ? [criar("span", {}, texto), item] : [item]));

// def.nomes: os três dados da API, o total, os números e os nomes das partes.
// def.acompanha: campo que diz se a divisão é direta ou inversa.
export function criarDivisao(def) {
  const [nomeTotal, nomeNumeros, nomePartes] = def.nomes;
  const aviso = criar("p", { className: "aviso", id: `aviso-divisao-${++contador}`, hidden: true });
  const linhaSoma = criar("div", { className: "proporcao partes" });
  const linhaFracoes = criar("div", { className: "proporcao partes" });
  const mais = criar("button", { type: "button" }, "+ Adicionar parte");
  const menos = criar("button", { type: "button" }, "Remover parte");
  let inversa = false;
  let total;
  let partes = [];

  const entradas = () => [total, ...partes.flatMap((p) => [p.nome, p.numero])];

  function limparAviso() {
    aviso.hidden = true;
    entradas().forEach((e) => e.removeAttribute("aria-invalid"));
  }

  function recusar(entrada, mensagem) {
    entrada.setAttribute("aria-invalid", "true");
    aviso.textContent = mensagem;
    aviso.hidden = false;
    throw Object.assign(new Error(mensagem), { entrada });
  }

  function criarEntrada(valor, dica, aoMudar = () => {}) {
    const entrada = criar("input", { type: "text", autocapitalize: "none", spellcheck: false, value: valor, placeholder: dica });
    const ajustar = () => { entrada.style.width = `${Math.max(4, (entrada.value || dica).length + 2.5)}ch`; };
    ajustar();
    entrada.setAttribute("aria-describedby", aviso.id);
    entrada.addEventListener("input", () => { limparAviso(); ajustar(); aoMudar(); });
    return entrada;
  }

  function criarParte(i, numero) {
    const naSoma = criar("strong");
    const parte = { naSoma, numero: criarEntrada(numero === undefined ? "" : escreverNumero(numero), `n${INDICES[i]}`) };
    parte.nome = criarEntrada(LETRAS[i], LETRAS[i], () => nomear(parte, i));
    nomear(parte, i);
    return parte;
  }

  // O nome dado à parte aparece também na soma.
  function nomear(parte, i) {
    const nome = parte.nome.value.trim() || LETRAS[i];
    parte.naSoma.textContent = nome;
    parte.nome.setAttribute("aria-label", `Nome da parte ${i + 1}`);
    parte.numero.setAttribute("aria-label", `Número da parte ${nome}`);
  }

  function desenhar() {
    linhaSoma.replaceChildren(...intercalar(partes.map((p) => p.naSoma), "+"), criar("span", {}, "="), total);
    linhaFracoes.replaceChildren(...intercalar(partes.map((p) => fracao(p.nome, inversa ? fracao("1", p.numero) : p.numero)), "="));
    mais.hidden = partes.length >= LETRAS.length;
    menos.hidden = partes.length <= MINIMO;
  }

  mais.addEventListener("click", () => {
    limparAviso();
    partes.push(criarParte(partes.length));
    desenhar();
    partes.at(-1).numero.focus();
  });
  menos.addEventListener("click", () => {
    limparAviso();
    partes.pop();
    desenhar();
    partes.at(-1).numero.focus();
  });

  function lerValor(entrada) {
    if (!entrada.value.trim()) recusar(entrada, "Preencha todos os valores.");
    try {
      return lerNumero(entrada.value);
    } catch (erro) {
      return recusar(entrada, erro.message);
    }
  }

  return {
    el: criar("fieldset", { className: "largo" }, criar("legend", {}, def.rotulo),
      criar("div", { className: "caixa" }, linhaSoma, linhaFracoes, aviso), criar("div", { className: "botoes" }, mais, menos)),
    ajustar(tipo) {
      inversa = tipo === "inversa";
      limparAviso();
      desenhar();
    },
    ler() {
      limparAviso();
      const lidos = { [nomeTotal]: lerValor(total), [nomeNumeros]: partes.map((p) => lerValor(p.numero)) };
      const nomes = [];
      partes.forEach(({ nome }, i) => {
        const texto = nome.value.trim() || LETRAS[i];
        if (!ehNome(texto)) recusar(nome, "O nome da parte deve começar com uma letra, como a ou ana.");
        if (nomes.includes(texto)) recusar(nome, `Escolha outro nome: ${texto} já é usado nesta conta.`);
        nomes.push(texto);
      });
      return { ...lidos, [nomePartes]: nomes };
    },
    escrever(valores) {
      const numeros = valores[nomeNumeros] ?? [undefined, undefined, undefined];
      const nomes = valores[nomePartes] ?? [];
      total = criarEntrada(valores[nomeTotal] === undefined ? "" : escreverNumero(valores[nomeTotal]), "total");
      total.setAttribute("aria-label", "Total a dividir");
      partes = numeros.map((numero, i) => {
        const parte = criarParte(i, numero);
        parte.nome.value = nomes[i] ?? LETRAS[i];
        nomear(parte, i);
        return parte;
      });
      limparAviso();
      desenhar();
    },
  };
}
