// Listas que andam em par, digitadas em uma tabela: uma linha por item e uma coluna para cada dado.
import { escreverNumero, lerNumero } from "./numeros.js";

const LETRAS = "ABCDEFGHIJKLMNOPQRST";
let contador = 0;

function criar(tag, propriedades = {}, ...filhos) {
  const el = Object.assign(document.createElement(tag), propriedades);
  el.append(...filhos);
  return el;
}

// "35; 37" vira ["35", "37"]. Um espaço só separa se estiver entre dois números: "2 * 10^-5" continua inteiro.
export function separarColagem(texto, tipo) {
  const partes = texto.split(tipo === "texto" ? /[;,\n]/ : /[;\n]|(?<=[\d.,])\s+(?=[-−–+]?[\d.,])/);
  return partes.map((t) => t.trim().replace(/,$/, ""));
}

// def.nomes: os dados da API, um para cada item de def.colunas: { rotulo, unidade, tipo: "numero" ou "texto" }.
// Uma coluna de números vira uma lista; uma de textos, um só texto, como "C; H".
// Uma coluna com "opcional" pode ficar toda vazia, e então não é enviada; se uma célula dela for usada, as outras são pedidas.
// def.item: o que cada linha guarda, como "isótopo". Com def.numeracao "letras", as linhas são A, B, C.
export function criarTabela(def) {
  const { nomes, colunas, item, minimo, maximo } = def;
  const aviso = criar("p", { className: "aviso", id: `aviso-tabela-${++contador}`, hidden: true });
  const corpo = criar("tbody");
  const mais = criar("button", { type: "button" }, `+ Adicionar ${item}`);
  const nomeDaLinha = (i) => (def.numeracao === "letras" ? LETRAS[i] : String(i + 1));
  const titulos = colunas.map(({ rotulo, unidade = "" }) =>
    criar("th", { scope: "col" }, rotulo, ...(unidade ? [" ", criar("span", { className: "unidade" }, `(${unidade})`)] : [])));
  const tabela = criar("table", { className: "tabela-de-pares" },
    criar("thead", {}, criar("tr", {}, criar("th", { scope: "col" }, def.numeracao === "letras" ? "" : "nº"), ...titulos, criar("td"))), corpo);
  let linhas = []; // [{ entradas, numero, remover, tr }]

  function limparAviso() {
    aviso.hidden = true;
    linhas.forEach((l) => l.entradas.forEach((e) => e.removeAttribute("aria-invalid")));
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

  function lugarDe(entrada) {
    const i = linhas.findIndex((l) => l.entradas.includes(entrada));
    return [i, linhas[i].entradas.indexOf(entrada)];
  }

  function focar(entrada) {
    entrada.focus();
    entrada.select();
  }

  // Preenche a partir da célula, para baixo e para a direita. grade: uma lista de textos por linha. Devolve quantas linhas couberam.
  function preencher(entrada, grade) {
    const [i, j] = lugarDe(entrada);
    const cabem = grade.slice(0, maximo - i);
    cabem.forEach((textos, k) => {
      const linha = linhas[i + k] ?? criarLinha();
      textos.slice(0, colunas.length - j).forEach((texto, c) => {
        if (texto || (k === 0 && c === 0)) linha.entradas[j + c].value = texto;
      });
    });
    atualizar();
    const ultima = linhas[i + cabem.length - 1].entradas[j];
    ultima.focus();
    ultima.setSelectionRange(ultima.value.length, ultima.value.length);
    if (grade.slice(cabem.length).flat().some(Boolean)) avisar(`Cabem até ${maximo} linhas. Os outros valores ficaram de fora.`);
  }

  // Enter vai para a célula de baixo e, no fim da coluna, para a primeira vazia que restar, até em outra tabela do formulário. Sem nenhuma, calcula.
  function proxima(entrada) {
    const [i, j] = lugarDe(entrada);
    const todas = entrada.form?.querySelectorAll(".tabela-de-pares input") ?? linhas.flatMap((l) => l.entradas);
    return linhas[i + 1]?.entradas[j] ?? [...todas].find((e) => e !== entrada && !e.value.trim() && !e.podeFicarVazia);
  }

  function criarEntrada(valor, { tipo, opcional }) {
    const entrada = criar("input", { type: "text", autocapitalize: "none", spellcheck: false, value: valor });
    entrada.setAttribute("aria-describedby", aviso.id);
    entrada.podeFicarVazia = Boolean(opcional);
    entrada.addEventListener("input", () => {
      limparAviso();
      const partes = separarColagem(entrada.value, tipo);
      if (partes.length > 1) preencher(entrada, partes.map((parte) => [parte]));
    });
    // Células copiadas de uma planilha vêm com quebras de linha e tabulações, que um espaço de uma linha só perderia.
    entrada.addEventListener("paste", (e) => {
      const texto = e.clipboardData.getData("text").trim();
      if (!/[\n\t]/.test(texto)) return;
      e.preventDefault();
      limparAviso();
      preencher(entrada, texto.split(/\r?\n/).map((linha) => linha.split("\t").map((t) => t.trim())));
    });
    entrada.addEventListener("keydown", (e) => {
      const [i, j] = lugarDe(entrada);
      const destino = { Enter: proxima(entrada), ArrowDown: linhas[i + 1]?.entradas[j], ArrowUp: linhas[i - 1]?.entradas[j] }[e.key];
      if (!destino) return;
      e.preventDefault();
      focar(destino);
    });
    return entrada;
  }

  function criarLinha(valores = []) {
    const linha = { entradas: colunas.map((coluna, j) => criarEntrada(valores[j] ?? "", coluna)), numero: criar("th", { scope: "row" }) };
    linha.remover = criar("button", { type: "button" }, "×");
    linha.remover.addEventListener("click", () => {
      const i = linhas.indexOf(linha);
      linhas.splice(i, 1);
      linha.tr.remove();
      limparAviso();
      atualizar();
      linhas[Math.min(i, linhas.length - 1)].entradas[0].focus();
    });
    linha.tr = criar("tr", {}, linha.numero, ...linha.entradas.map((e) => criar("td", {}, e)), criar("td", {}, linha.remover));
    linhas.push(linha);
    corpo.append(linha.tr);
    return linha;
  }

  function atualizar() {
    linhas.forEach(({ entradas, numero, remover }, i) => {
      const nome = nomeDaLinha(i);
      numero.textContent = nome;
      entradas.forEach((e, j) => e.setAttribute("aria-label", `${colunas[j].rotulo}${colunas[j].unidade ? ` (${colunas[j].unidade})` : ""}, ${item} ${nome}`));
      remover.setAttribute("aria-label", `Remover ${item} ${nome}`);
      remover.hidden = linhas.length <= minimo;
    });
    mais.hidden = linhas.length >= maximo;
  }

  mais.addEventListener("click", () => {
    const linha = criarLinha();
    atualizar();
    linha.entradas[0].focus();
  });

  function lerCelula(entrada, i, { rotulo, tipo }) {
    const texto = entrada.value.trim();
    const lugar = `${rotulo}, linha ${nomeDaLinha(i)}`;
    if (!texto) recusar(entrada, `Preencha: ${lugar}.${i >= minimo ? " Se não precisar desta linha, remova-a." : ""}`);
    if (tipo === "texto") return texto;
    try {
      return lerNumero(texto);
    } catch (erro) {
      return recusar(entrada, `${lugar}: ${erro.message}`);
    }
  }

  // Sem "nome": preenche vários dados da API de uma vez.
  return {
    el: criar("fieldset", { className: "largo" }, criar("legend", {}, def.rotulo), tabela, aviso, mais),
    ler() {
      limparAviso();
      // Só as linhas vazias do fim são ignoradas: pular uma do meio mudaria o número das outras.
      const usadas = linhas.findLastIndex((l) => l.entradas.some((e) => e.value.trim())) + 1;
      if (!usadas && !def.obrigatorio) return {};
      const cobradas = linhas.slice(0, Math.max(usadas, minimo));
      const vazia = colunas.map(({ opcional }, j) => opcional && cobradas.every((l) => !l.entradas[j].value.trim()));
      const lidas = cobradas.map((l, i) => l.entradas.map((e, j) => (vazia[j] ? undefined : lerCelula(e, i, colunas[j]))));
      return Object.fromEntries(nomes.flatMap((nome, j) => {
        if (vazia[j]) return [];
        const valores = lidas.map((l) => l[j]);
        return [[nome, colunas[j].tipo === "texto" ? valores.join("; ") : valores]];
      }));
    },
    escrever(valores) {
      const listas = nomes.map((nome, j) => {
        const v = valores[nome] ?? [];
        return colunas[j].tipo === "texto" ? (v.length ? separarColagem(v, "texto") : []) : v.map(escreverNumero);
      });
      linhas = [];
      corpo.replaceChildren();
      const quantas = Math.max(minimo, ...listas.map((l) => l.length));
      for (let i = 0; i < quantas; i++) criarLinha(listas.map((l) => l[i]));
      limparAviso();
      atualizar();
    },
  };
}
