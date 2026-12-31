// Lista de números com um espaço para cada um, no lugar de um texto separado por ponto e vírgula.
import { escreverNumero, lerNumero } from "./numeros.js";
import { substancias, subscrever } from "./quimica.js";

let contador = 0;

function criar(tag, propriedades = {}, ...filhos) {
  const el = Object.assign(document.createElement(tag), propriedades);
  el.append(...filhos);
  return el;
}

// def.itens: { minimo, maximo, nome }, em que nome é o que cada espaço recebe, como "número".
// Com def.da_equacao, há um espaço para cada substância da equação química, com o nome dela em cima.
export function criarLista(def) {
  const { minimo, maximo, nome } = def.itens;
  const grade = criar("ol", { className: "itens" });
  const aviso = criar("p", { className: "aviso", id: `aviso-lista-${++contador}`, hidden: true });
  const mais = criar("button", { type: "button" }, `+ Adicionar ${nome}`);
  const espera = criar("p", { className: "dica", hidden: true }, "Escreva a equação: aparece um espaço para cada substância.");
  let entradas = [];
  let nomes = []; // as substâncias da equação
  let campoDaEquacao;

  // Avisa o formulário quando a lista muda por um botão, e não pela digitação.
  const avisarMudanca = () => grade.dispatchEvent(new Event("input", { bubbles: true }));

  function limparAviso() {
    aviso.hidden = true;
    entradas.forEach((e) => e.removeAttribute("aria-invalid"));
  }

  function desenhar() {
    grade.replaceChildren(...entradas.map((entrada, i) => {
      entrada.setAttribute("aria-label", `${def.rotulo}: ${nomes[i] ?? `${nome} ${i + 1}`}`);
      if (nomes.length) return criar("li", { className: "com-nome" }, criar("span", { ariaHidden: "true" }, subscrever(nomes[i])), entrada);
      const remover = criar("button", { type: "button", hidden: entradas.length <= minimo }, "×");
      remover.setAttribute("aria-label", `Remover ${nome} ${i + 1}`);
      remover.addEventListener("click", () => {
        entradas.splice(i, 1);
        limparAviso();
        desenhar();
        entradas[Math.min(i, entradas.length - 1)].focus();
        avisarMudanca();
      });
      return criar("li", {}, entrada, remover);
    }));
    mais.hidden = entradas.length >= maximo || Boolean(def.da_equacao);
    grade.hidden = Boolean(def.da_equacao) && !nomes.length;
    espera.hidden = !grade.hidden;
  }

  function novaEntrada(valor = "") {
    const entrada = criar("input", { type: "text", value: valor, autocapitalize: "none", spellcheck: false });
    entrada.setAttribute("aria-describedby", aviso.id);
    entrada.addEventListener("input", () => {
      limparAviso();
      if (/[;\s]/.test(entrada.value)) distribuir(entrada);
    });
    return entrada;
  }

  // Colar "12; 18; 30" preenche um espaço para cada número, e digitar ";" passa ao próximo.
  function distribuir(entrada) {
    const partes = entrada.value.trimStart().split(/[;\s]+/).map((t) => t.replace(/,$/, ""));
    const inicio = entradas.indexOf(entrada);
    const cabem = partes.slice(0, (nomes.length || maximo) - inicio);
    cabem.forEach((parte, k) => {
      entradas[inicio + k] ??= novaEntrada();
      if (parte || k === 0) entradas[inicio + k].value = parte;
    });
    desenhar();
    entradas[inicio + cabem.length - 1].focus();
    if (partes.slice(maximo - inicio).some(Boolean)) avisar(`Cabem até ${nomes.length || maximo} valores. Os outros ficaram de fora.`);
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

  mais.addEventListener("click", () => {
    entradas.push(novaEntrada());
    desenhar();
    entradas.at(-1).focus();
  });

  return {
    nome: def.nome,
    texto: () => entradas.map((e) => e.value.trim()).filter(Boolean).join("; "),
    el: criar("fieldset", { className: "largo" }, criar("legend", {}, def.rotulo), espera, grade, aviso, mais),
    // Chamada a cada mudança no campo da equação. Os valores já digitados ficam no lugar.
    seguirEquacao(campo) {
      campoDaEquacao = campo;
      const novos = substancias(campo.texto());
      if (novos.join() === nomes.join() && (nomes.length === entradas.length || !nomes.length)) return;
      nomes = novos.length <= maximo ? novos : [];
      while (entradas.length < nomes.length) entradas.push(novaEntrada());
      if (nomes.length) entradas.length = nomes.length;
      limparAviso();
      desenhar();
    },
    // Espaços vazios são ignorados, desde que reste o mínimo de números.
    ler() {
      limparAviso();
      if (def.da_equacao) {
        if (!nomes.length) {
          const mensagem = "Escreva a equação com uma seta, como em H2 + O2 -> H2O.";
          campoDaEquacao.recusar(mensagem);
          throw Object.assign(new Error(mensagem), { entrada: campoDaEquacao.entrada });
        }
        const vazia = entradas.findIndex((e) => !e.value.trim());
        if (vazia >= 0) recusar(entradas[vazia], `Preencha o valor de ${subscrever(nomes[vazia])}.`);
      }
      const preenchidas = entradas.filter((e) => e.value.trim());
      const valores = preenchidas.map((entrada) => {
        try {
          return lerNumero(entrada.value);
        } catch (erro) {
          return recusar(entrada, erro.message);
        }
      });
      if (!valores.length && !def.obrigatorio) return undefined;
      if (valores.length < minimo) recusar(entradas.find((e) => !e.value.trim()), `Preencha pelo menos ${minimo} espaços.`);
      return valores;
    },
    escrever(valores = []) {
      const textos = valores.map(escreverNumero);
      while (textos.length < minimo) textos.push("");
      entradas = textos.map(novaEntrada);
      limparAviso();
      desenhar();
    },
  };
}
