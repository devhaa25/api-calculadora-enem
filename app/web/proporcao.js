// Regra de três: a fórmula é o próprio formulário. A conta segue as frações como o aluno as escreveu.
import { escreverNumero, lerNumero } from "./numeros.js";
import { ehNome as ehVariavel } from "./variavel.js";

const LADOS = [["cima", "em cima", "₁"], ["baixo", "embaixo", "₂"]];
const LETRAS = "ABC";
const SINAIS = ["", "=", "·"];
const PADRAO = "x";
let contador = 0;

function criar(tag, propriedades = {}, ...filhos) {
  const el = Object.assign(document.createElement(tag), propriedades);
  el.append(...filhos);
  return el;
}

// def.nomes: os dois dados da API, as frações e o nome da variável.
export function criarProporcao(def) {
  const [nomeFracoes, nomeVariavel] = def.nomes;
  const conta = criar("div", { className: "proporcao" });
  const aviso = criar("p", { className: "aviso", id: `aviso-proporcao-${++contador}`, hidden: true });
  let fracoes = [];
  let quantidade = 2;
  let variavel = PADRAO;

  const visiveis = () => fracoes.slice(0, quantidade);
  const entradas = (lista) => lista.flatMap((f) => [f.cima, f.baixo]);

  function limparAviso() {
    aviso.hidden = true;
    entradas(fracoes).forEach((e) => e.removeAttribute("aria-invalid"));
  }

  function recusar(entrada, mensagem) {
    entrada.setAttribute("aria-invalid", "true");
    aviso.textContent = mensagem;
    aviso.hidden = false;
    throw Object.assign(new Error(mensagem), { entrada });
  }

  function guardar(entrada, texto) {
    if (entrada.value !== texto) entrada.value = texto;
    entrada.style.width = `${Math.max(4, texto.length + 2.5)}ch`;
  }

  function aoDigitar(entrada) {
    limparAviso();
    guardar(entrada, entrada.value);
    if (!ehVariavel(entrada.value)) return;
    variavel = entrada.value.trim();
    // Só existe uma incógnita: escrevê-la em um lugar tira a anterior.
    for (const outra of entradas(fracoes)) if (outra !== entrada && ehVariavel(outra.value)) guardar(outra, "");
  }

  function criarFracao(i, valores = {}) {
    const fracao = {};
    for (const [lado, extenso, indice] of LADOS) {
      const entrada = criar("input", { type: "text", autocapitalize: "none", spellcheck: false, placeholder: LETRAS[i] + indice });
      entrada.setAttribute("aria-label", `Grandeza ${i + 1}, ${extenso}`);
      entrada.setAttribute("aria-describedby", aviso.id);
      const v = valores[lado];
      guardar(entrada, v === null ? variavel : v === undefined ? "" : escreverNumero(v));
      entrada.addEventListener("input", () => aoDigitar(entrada));
      fracao[lado] = entrada;
    }
    const bloco = criar("div", { className: "bloco" }, criar("span", { className: "legenda" }, `Grandeza ${i + 1}`),
      criar("span", { className: "fracao" }, criar("span", {}, fracao.cima), criar("span", {}, fracao.baixo)));
    fracao.el = criar("div", { className: "fator" }, ...(i ? [criar("span", { className: "sinal" }, SINAIS[i])] : []), bloco);
    return fracao;
  }

  const desenhar = () => conta.replaceChildren(...visiveis().map((f) => f.el));

  return {
    el: criar("fieldset", { className: "largo" }, criar("legend", {}, def.rotulo), criar("div", { className: "caixa" }, conta, aviso)),
    variavel: () => variavel,
    // Chamada quando o aluno troca entre simples (2) e composta (3). A terceira fração é guardada.
    ajustar(n) {
      quantidade = n;
      limparAviso();
      desenhar();
    },
    ler() {
      limparAviso();
      const ler = (entrada) => {
        if (!entrada.value.trim()) recusar(entrada, "Preencha todos os valores. No que você procura, digite uma letra.");
        if (ehVariavel(entrada.value)) return null;
        try {
          return lerNumero(entrada.value);
        } catch (erro) {
          return recusar(entrada, erro.message);
        }
      };
      const lidas = visiveis().map((f) => ({ cima: ler(f.cima), baixo: ler(f.baixo) }));
      if (!lidas.some((f) => f.cima === null || f.baixo === null)) {
        recusar(fracoes[0].cima, "Digite uma letra, como x, no valor que você procura.");
      }
      return { [nomeFracoes]: lidas, [nomeVariavel]: variavel };
    },
    escrever(valores) {
      variavel = valores[nomeVariavel] ?? PADRAO;
      const lista = valores[nomeFracoes] ?? [{ cima: null }];
      fracoes = [0, 1, 2].map((i) => criarFracao(i, lista[i]));
      limparAviso();
      desenhar();
    },
  };
}
