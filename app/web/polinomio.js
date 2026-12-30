// Polinômio com um espaço por coeficiente: P(x) = [1]·x² + [5]·x + [9]. Espaço vazio vale 0.
import { escreverNumero, lerNumero } from "./numeros.js";

const EXPOENTES = "⁰¹²³⁴⁵⁶⁷⁸⁹";
const potencia = (n) => (n > 1 ? `x${String(n).replace(/\d/g, (d) => EXPOENTES[d])}` : "x");
let contador = 0;

function criar(tag, propriedades = {}, ...filhos) {
  const el = Object.assign(document.createElement(tag), propriedades);
  el.append(...filhos);
  return el;
}

// def.graus: { minimo, maximo, inicial }; def.letra: "P"; def.inteiros: só aceita coeficientes inteiros.
export function criarPolinomio(def) {
  const { minimo, maximo, inicial } = def.graus;
  const aviso = criar("p", { className: "aviso", id: `polinomio-${++contador}-aviso`, hidden: true });
  const termos = criar("div", { className: "caixa polinomio" });
  const mais = criar("button", { type: "button" }, "+ Aumentar grau");
  const menos = criar("button", { type: "button" }, "- Diminuir grau");
  let entradas = []; // do maior grau para o menor

  function limparAviso() {
    aviso.hidden = true;
    entradas.forEach((e) => e.removeAttribute("aria-invalid"));
  }

  function avisar(mensagem) {
    aviso.textContent = mensagem;
    aviso.hidden = false;
  }

  function recusar(entrada, mensagem) {
    entrada.setAttribute("aria-invalid", "true");
    avisar(mensagem);
    throw Object.assign(new Error(mensagem), { entrada });
  }

  function novaEntrada(valor = "") {
    const entrada = criar("input", { type: "text", value: valor, placeholder: "0", autocapitalize: "none", spellcheck: false });
    entrada.setAttribute("aria-describedby", aviso.id);
    entrada.addEventListener("input", () => {
      limparAviso();
      if (/[;\s]/.test(entrada.value.trim())) distribuir(entrada);
      ajustarLargura(entrada);
    });
    return entrada;
  }

  const ajustarLargura = (entrada) => { entrada.style.width = `${Math.max(4, entrada.value.length + 2.5)}ch`; };

  // Colar "1; -6; 11; -6" preenche um espaço para cada coeficiente, com o grau que for preciso.
  function distribuir(entrada) {
    const partes = entrada.value.trim().split(/[;\s]+/).map((t) => t.replace(/,$/, "")).filter(Boolean);
    const inicio = entradas.indexOf(entrada);
    const cabem = partes.slice(0, maximo + 1 - inicio);
    cabem.forEach((parte, k) => {
      entradas[inicio + k] ??= novaEntrada();
      entradas[inicio + k].value = parte;
    });
    desenhar();
    entradas[inicio + cabem.length - 1].focus();
    if (partes.length > cabem.length) avisar(`O grau máximo é ${maximo}. Os outros coeficientes ficaram de fora.`);
  }

  function desenhar() {
    const grau = entradas.length - 1;
    termos.replaceChildren(criar("span", {}, `${def.letra}(x) =`), ...entradas.map((entrada, i) => {
      const n = grau - i;
      entrada.setAttribute("aria-label", `${def.rotulo}: ${n ? `coeficiente de ${n > 1 ? `x elevado a ${n}` : "x"}` : "termo independente"}`);
      ajustarLargura(entrada);
      return criar("span", { className: "termo" }, entrada, n ? `·${potencia(n)} +` : "");
    }));
    mais.disabled = grau >= maximo;
    menos.disabled = grau <= minimo;
  }

  mais.addEventListener("click", () => {
    entradas.unshift(novaEntrada());
    limparAviso();
    desenhar();
    entradas[0].focus();
  });
  menos.addEventListener("click", () => {
    entradas.shift();
    limparAviso();
    desenhar();
  });

  return {
    nome: def.nome,
    texto: () => entradas.map((e) => e.value.trim() || "0").join("; "),
    el: criar("fieldset", { className: "largo" }, criar("legend", {}, def.rotulo), termos, aviso,
      criar("div", { className: "botoes" }, mais, menos)),
    ler() {
      limparAviso();
      if (entradas.every((e) => !e.value.trim())) recusar(entradas[0], "Preencha os coeficientes.");
      return entradas.map((entrada) => {
        if (!entrada.value.trim()) return 0;
        let numero;
        try {
          numero = lerNumero(entrada.value);
        } catch (erro) {
          return recusar(entrada, erro.message);
        }
        if (def.inteiros && !Number.isInteger(numero)) recusar(entrada, "Aqui os coeficientes devem ser inteiros.");
        return numero;
      });
    },
    escrever(valores) {
      entradas = valores ? valores.map((v) => novaEntrada(escreverNumero(v))) : Array.from({ length: inicial + 1 }, () => novaEntrada());
      limparAviso();
      desenhar();
    },
  };
}
