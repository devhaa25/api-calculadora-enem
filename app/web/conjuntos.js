// Conjuntos pelos elementos: um campo para cada um, em ordem alfabética, e a escrita {1, 2, 3} embaixo.
import { montarModelo } from "./modelo.js";
import { escreverNumero, lerLista } from "./numeros.js";

const LETRAS = "ABCDEF";
const MINIMO = 2;
const MAIS_ELEMENTOS = 20; // o mesmo limite da API
let contador = 0;

function criar(tag, propriedades = {}, ...filhos) {
  const el = Object.assign(document.createElement(tag), propriedades);
  el.append(...filhos);
  return el;
}

export function criarConjuntos(def) {
  const id = `conjuntos-${++contador}`;
  const lista = criar("div", { className: "conjuntos" });
  const aviso = criar("p", { className: "aviso", id: `${id}-aviso`, hidden: true });
  const escrita = criar("div", { className: "caixa modelo" });
  const mais = criar("button", { type: "button" });
  const menos = criar("button", { type: "button" });
  let entradas = [];

  function limparAviso() {
    aviso.hidden = true;
    entradas.forEach((e) => e.removeAttribute("aria-invalid"));
  }

  function escreverConjuntos() {
    const linhas = entradas.map((_, i) => `${LETRAS[i]}: {=${i}:${LETRAS[i].toLowerCase()}₁, ${LETRAS[i].toLowerCase()}₂, …}`);
    escrita.replaceChildren(...montarModelo(linhas, (i) => entradas[i].value, () => "lista"));
  }

  function novaEntrada(valores) {
    const entrada = criar("input", {
      type: "text", autocapitalize: "none", spellcheck: false, value: valores?.map(escreverNumero).join("; ") ?? "",
    });
    entrada.setAttribute("aria-describedby", aviso.id);
    entrada.addEventListener("input", () => { limparAviso(); escreverConjuntos(); });
    return entrada;
  }

  function desenhar() {
    lista.replaceChildren(...entradas.map((entrada, i) => {
      entrada.id = `${id}-${LETRAS[i]}`;
      return criar("div", { className: "campo" }, criar("label", { htmlFor: entrada.id }, `Conjunto ${LETRAS[i]}`), entrada);
    }));
    mais.textContent = `+ Adicionar conjunto ${LETRAS[entradas.length] ?? ""}`;
    mais.hidden = entradas.length >= LETRAS.length;
    menos.textContent = `Remover conjunto ${LETRAS[entradas.length - 1]}`;
    menos.hidden = entradas.length <= MINIMO;
    limparAviso();
    escreverConjuntos();
  }

  mais.addEventListener("click", () => {
    entradas.push(novaEntrada());
    desenhar();
    entradas.at(-1).focus();
  });
  menos.addEventListener("click", () => {
    entradas.pop();
    desenhar();
    entradas.at(-1).focus();
  });

  return {
    nome: def.nome,
    el: criar("fieldset", { className: "largo" }, criar("legend", {}, def.rotulo), lista, aviso, escrita,
      criar("div", { className: "botoes" }, mais, menos)),
    ler() {
      limparAviso();
      return entradas.map((entrada, i) => {
        try {
          const lidos = lerLista(entrada.value);
          if (!lidos.length) throw new Error(`Digite os elementos do conjunto ${LETRAS[i]}.`);
          if (lidos.length > MAIS_ELEMENTOS) throw new Error(`O conjunto ${LETRAS[i]} pode ter até ${MAIS_ELEMENTOS} elementos.`);
          return lidos;
        } catch (erro) {
          entrada.setAttribute("aria-invalid", "true");
          aviso.textContent = erro.message;
          aviso.hidden = false;
          throw Object.assign(erro, { entrada });
        }
      });
    },
    escrever(valores = [undefined, undefined]) {
      entradas = valores.map(novaEntrada);
      desenhar();
    },
  };
}
