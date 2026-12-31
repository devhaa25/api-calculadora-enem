// Calculadora estatística: uma tabela com os valores (x) e a frequência opcional (f), e um teclado que escreve nela.
import { escreverNumero, lerNumero } from "./numeros.js";

const MAXIMO = 100; // linhas
const INICIAIS = 5;
let contador = 0;

function criar(tag, propriedades = {}, ...filhos) {
  const el = Object.assign(document.createElement(tag), propriedades);
  el.append(...filhos);
  return el;
}

// def.nomes: os dois dados da API, os valores e as frequências.
export function criarEstatistica(def) {
  const [nomeValores, nomeFrequencias] = def.nomes;
  const aviso = criar("p", { className: "aviso", id: `aviso-estatistica-${++contador}`, hidden: true });
  const corpo = criar("tbody");
  const visor = criar("div", { className: "visor-tabela" }, criar("table", {},
    criar("thead", {}, criar("tr", {}, criar("th", {}, "nº"), criar("th", {}, "Valor (x)"), criar("th", {}, "Frequência (f)"))), corpo));
  let linhas = []; // [{ x, f, tr }]
  let ativa;
  let montada = false;

  const coluna = (entrada) => (linhas.some((l) => l.x === entrada) ? "x" : "f");
  const linhaDe = (entrada) => linhas.findIndex((l) => l.x === entrada || l.f === entrada);

  function limparAviso() {
    aviso.hidden = true;
    linhas.forEach(({ x, f }) => [x, f].forEach((e) => e.removeAttribute("aria-invalid")));
  }

  function recusar(entrada, mensagem) {
    entrada.setAttribute("aria-invalid", "true");
    aviso.textContent = mensagem;
    aviso.hidden = false;
    throw Object.assign(new Error(mensagem), { entrada });
  }

  function criarEntrada(valor) {
    // O teclado do celular não abre: a calculadora tem o próprio. O do computador funciona normalmente.
    const entrada = criar("input", { type: "text", inputMode: "none", autocapitalize: "none", spellcheck: false, value: valor });
    entrada.setAttribute("aria-describedby", aviso.id);
    entrada.addEventListener("focus", () => ativar(entrada));
    entrada.addEventListener("input", () => {
      limparAviso();
      if (/[;\s]/.test(entrada.value.trim())) distribuir(entrada);
      completar();
    });
    entrada.addEventListener("keydown", (e) => {
      const passo = { Enter: 1, ArrowDown: 1, ArrowUp: -1 }[e.key];
      if (!passo) return;
      // Enter em uma célula vazia calcula, como o "=" de uma calculadora.
      if (e.key === "Enter" && !entrada.value.trim()) return;
      e.preventDefault();
      mover(passo);
    });
    return entrada;
  }

  function criarLinha(x = "", f = "") {
    const linha = { x: criarEntrada(x), f: criarEntrada(f) };
    linha.numero = criar("th", { scope: "row" });
    linha.tr = criar("tr", {}, linha.numero, criar("td", {}, linha.x), criar("td", {}, linha.f));
    linhas.push(linha);
    corpo.append(linha.tr);
    return linha;
  }

  function numerar() {
    linhas.forEach((l, i) => {
      l.numero.textContent = i + 1;
      // O 1 aparece só onde vale: ao lado de um valor sem frequência.
      l.f.placeholder = l.x.value.trim() ? "1" : "";
      l.x.setAttribute("aria-label", `Valor ${i + 1}`);
      l.f.setAttribute("aria-label", `Frequência do valor ${i + 1}, opcional`);
    });
  }

  // Sempre há uma linha vazia no fim, para o próximo valor.
  function completar() {
    const ultima = linhas.at(-1);
    if ((ultima.x.value.trim() || ultima.f.value.trim()) && linhas.length < MAXIMO) criarLinha();
    numerar();
  }

  function ativar(entrada) {
    ativa = entrada;
    linhas.forEach((l) => l.tr.classList.toggle("ativa", l.x === entrada || l.f === entrada));
  }

  function focar(entrada) {
    ativar(entrada);
    entrada.focus({ preventScroll: true });
  }

  function mover(passo) {
    const destino = linhas[linhaDe(ativa) + passo];
    if (!destino) return;
    focar(destino[coluna(ativa)]);
    // Só a tabela rola, e não a página inteira.
    visor.scrollTop = destino.tr.offsetTop - visor.clientHeight / 2;
  }

  // Colar "7; 8; 9" preenche a coluna para baixo.
  function distribuir(entrada) {
    const partes = entrada.value.split(/[;\s]+/).map((t) => t.replace(/,$/, "")).filter(Boolean);
    const [inicio, qual] = [linhaDe(entrada), coluna(entrada)];
    const cabem = partes.slice(0, MAXIMO - inicio);
    cabem.forEach((parte, k) => { (linhas[inicio + k] ?? criarLinha())[qual].value = parte; });
    if (partes.length > cabem.length) {
      aviso.textContent = `Cabem até ${MAXIMO} linhas. Os outros valores ficaram de fora.`;
      aviso.hidden = false;
    }
  }

  function digitar(texto) {
    const [de, ate] = [ativa.selectionStart, ativa.selectionEnd];
    ativa.setRangeText(texto, de, ate, "end");
    ativa.dispatchEvent(new Event("input", { bubbles: true }));
  }

  const acoes = {
    apagar() {
      if (ativa.selectionStart === ativa.selectionEnd && ativa.selectionStart > 0) ativa.setSelectionRange(ativa.selectionStart - 1, ativa.selectionEnd);
      digitar("");
    },
    sinal() {
      ativa.value = ativa.value.startsWith("-") ? ativa.value.slice(1) : `-${ativa.value}`;
      ativa.dispatchEvent(new Event("input", { bubbles: true }));
    },
    trocar() {
      focar(linhas[linhaDe(ativa)][coluna(ativa) === "x" ? "f" : "x"]);
    },
    subir: () => mover(-1),
    descer: () => mover(1),
    excluir() {
      const i = linhaDe(ativa);
      const qual = coluna(ativa);
      if (linhas.length === 1) linhas[0].x.value = linhas[0].f.value = "";
      else linhas.splice(i, 1)[0].tr.remove();
      limparAviso();
      completar();
      focar(linhas[Math.min(i, linhas.length - 1)][qual]);
    },
  };
  const TECLAS = [
    ["7"], ["8"], ["9"], ["⌫", "apagar", "Apagar o último algarismo"],
    ["4"], ["5"], ["6"], ["▲", "subir", "Linha de cima"],
    ["1"], ["2"], ["3"], ["▼", "descer", "Linha de baixo"],
    ["±", "sinal", "Trocar o sinal"], ["0"], [",", undefined, "Vírgula"], ["x⇄f", "trocar", "Trocar de coluna"],
    ["Excluir linha", "excluir"], ["OK", "descer", "Confirmar e ir para a próxima linha"],
  ];
  const teclado = criar("div", { className: "teclado" }, ...TECLAS.map(([texto, acao, descricao]) => {
    const tecla = criar("button", { type: "button", className: acao ? "operacao" : "" }, texto);
    if (descricao) tecla.setAttribute("aria-label", descricao);
    if (texto.length > 4 || texto === "OK") tecla.classList.add("dupla");
    // O cursor continua na célula enquanto se usa o teclado.
    tecla.addEventListener("pointerdown", (e) => e.preventDefault());
    tecla.addEventListener("mousedown", (e) => e.preventDefault());
    tecla.addEventListener("click", () => {
      if (document.activeElement !== ativa) ativa.focus({ preventScroll: true });
      if (acao) acoes[acao]();
      else digitar(texto);
    });
    return tecla;
  }));

  const el = criar("fieldset", { className: "largo" }, criar("legend", {}, def.rotulo),
    criar("div", { className: "calculadora-estatistica" }, visor, teclado), aviso);

  // Digitar sem clicar antes: o número vai para a célula marcada, como em uma calculadora de verdade.
  document.addEventListener("keydown", function aoTeclar(e) {
    if (!el.isConnected) {
      // O formulário já foi trocado por outro: este ouvinte não serve mais.
      if (montada) document.removeEventListener("keydown", aoTeclar);
      return;
    }
    montada = true;
    if (e.ctrlKey || e.altKey || e.metaKey || !/^([\d,.;-]|Backspace)$/.test(e.key)) return;
    if (e.target.closest?.("input, select, textarea, dialog")) return;
    // Com o foco na célula, o próprio navegador escreve a tecla nela.
    focar(ativa);
    ativa.setSelectionRange(ativa.value.length, ativa.value.length);
  });

  return {
    el,
    ler() {
      limparAviso();
      const numero = (entrada) => {
        try {
          return lerNumero(entrada.value);
        } catch (erro) {
          return recusar(entrada, erro.message);
        }
      };
      const usadas = linhas.filter((l) => l.x.value.trim() || l.f.value.trim());
      if (!usadas.length) recusar(linhas[0].x, "Digite pelo menos um valor na coluna x.");
      const comFrequencia = usadas.some((l) => l.f.value.trim());
      const valores = usadas.map((l) => (l.x.value.trim() ? numero(l.x) : recusar(l.x, "Falta o valor desta frequência.")));
      // Frequência em branco vale 1.
      const frequencias = usadas.map((l) => (l.f.value.trim() ? numero(l.f) : 1));
      return { [nomeValores]: valores, ...(comFrequencia && { [nomeFrequencias]: frequencias }) };
    },
    escrever(valores) {
      linhas = [];
      corpo.replaceChildren();
      const xs = valores[nomeValores] ?? [];
      const fs = valores[nomeFrequencias] ?? [];
      for (let i = 0; i < Math.max(INICIAIS, xs.length + 1); i++) {
        criarLinha(xs[i] === undefined ? "" : escreverNumero(xs[i]), fs[i] === undefined ? "" : escreverNumero(fs[i]));
      }
      numerar();
      limparAviso();
      visor.scrollTop = 0;
      ativar(linhas[0].x);
    },
  };
}
