// Aumentos e descontos: o valor inicial e uma linha por variação, com botões no lugar do sinal negativo.
import { montarModelo } from "./modelo.js";
import { escreverNumero, lerNumero } from "./numeros.js";

const MAXIMO = 10;
const TIPOS = [["Aumento", 1], ["Desconto", -1]];
let contador = 0;

function criar(tag, propriedades = {}, ...filhos) {
  const el = Object.assign(document.createElement(tag), propriedades);
  el.append(...filhos);
  return el;
}

// def.nomes: os dois dados da API, o valor inicial e as variações (descontos são negativos).
export function criarVariacoes(def) {
  const [nomeValor, nomeVariacoes] = def.nomes;
  const id = `variacoes-${++contador}`;
  const aviso = criar("p", { className: "aviso", id: `${id}-aviso`, hidden: true });
  const lista = criar("ol", { className: "variacoes" });
  const formula = criar("div", { className: "caixa modelo" });
  const mais = criar("button", { type: "button" }, "+ Adicionar variação");
  const valor = criarEntrada();
  valor.id = `${id}-valor`;
  let linhas = []; // [{ sinal, entrada, botoes, el }]

  function limparAviso() {
    aviso.hidden = true;
    [valor, ...linhas.map((l) => l.entrada)].forEach((e) => e.removeAttribute("aria-invalid"));
  }

  function recusar(entrada, mensagem) {
    entrada.setAttribute("aria-invalid", "true");
    aviso.textContent = mensagem;
    aviso.hidden = false;
    throw Object.assign(new Error(mensagem), { entrada });
  }

  function criarEntrada(texto = "") {
    const entrada = criar("input", { type: "text", autocapitalize: "none", spellcheck: false, value: texto });
    entrada.setAttribute("aria-describedby", aviso.id);
    entrada.addEventListener("input", () => { limparAviso(); escreverFormula(); });
    return entrada;
  }

  const semSimbolo = (entrada) => entrada.value.replace(/%/g, "").trim();

  // A fórmula mostra os fatores enquanto o aluno digita.
  function escreverFormula() {
    const variacoes = linhas.filter((l) => semSimbolo(l.entrada)).map((l) => (l.sinal < 0 ? "-" : "") + semSimbolo(l.entrada)).join("; ");
    const textos = { valor: valor.value, variacoes };
    formula.replaceChildren(...montarModelo(["valor final = {valor:valor inicial}·{!variacoes}"], (nome) => textos[nome], () => "numero"));
  }

  function criarLinha(numero) {
    const linha = { sinal: numero < 0 ? -1 : 1, entrada: criarEntrada(numero === undefined ? "" : escreverNumero(Math.abs(numero))) };
    linha.botoes = TIPOS.map(([nome, sinal]) => {
      const botao = criar("button", { type: "button" }, nome);
      botao.addEventListener("click", () => {
        linha.sinal = sinal;
        limparAviso();
        atualizar();
      });
      return botao;
    });
    linha.remover = criar("button", { type: "button", className: "remover" }, "×");
    linha.remover.addEventListener("click", () => {
      const i = linhas.indexOf(linha);
      linhas.splice(i, 1);
      linha.el.remove();
      limparAviso();
      atualizar();
      linhas[Math.min(i, linhas.length - 1)].entrada.focus();
    });
    linha.el = criar("li", {}, criar("span", { className: "segmento" }, ...linha.botoes),
      criar("span", { className: "porcento" }, linha.entrada, "%"), linha.remover);
    linhas.push(linha);
    lista.append(linha.el);
    return linha;
  }

  function atualizar() {
    linhas.forEach((linha, i) => {
      linha.entrada.setAttribute("aria-label", `${linha.sinal > 0 ? "Aumento" : "Desconto"} ${i + 1}, em porcentagem`);
      linha.botoes.forEach((b, k) => {
        b.setAttribute("aria-pressed", String(TIPOS[k][1] === linha.sinal));
        b.setAttribute("aria-label", `Variação ${i + 1}: ${TIPOS[k][0].toLowerCase()}`);
      });
      linha.remover.setAttribute("aria-label", `Remover variação ${i + 1}`);
      linha.remover.hidden = linhas.length === 1;
    });
    mais.hidden = linhas.length >= MAXIMO;
    escreverFormula();
  }

  mais.addEventListener("click", () => {
    const { entrada } = criarLinha();
    atualizar();
    entrada.focus();
  });

  function ler(entrada) {
    const texto = semSimbolo(entrada);
    if (!texto) recusar(entrada, "Preencha todos os valores.");
    try {
      return lerNumero(texto);
    } catch (erro) {
      return recusar(entrada, erro.message);
    }
  }

  return {
    el: criar("fieldset", { className: "largo" }, criar("legend", { className: "so-leitor" }, def.rotulo),
      criar("div", { className: "campo valor-inicial" }, criar("label", { htmlFor: valor.id }, "Valor inicial ", criar("span", { className: "unidade" }, "(R$)")), valor),
      criar("p", { className: "titulo-lista" }, "Variações, na ordem em que acontecem"), lista, aviso, mais, formula),
    ler() {
      limparAviso();
      const inicial = ler(valor);
      const variacoes = linhas.map((linha) => {
        const numero = ler(linha.entrada);
        if (numero < 0) recusar(linha.entrada, "Escreva sem o sinal negativo e escolha Desconto.");
        if (linha.sinal < 0 && numero > 100) recusar(linha.entrada, "Um desconto não pode passar de 100%.");
        return linha.sinal * numero;
      });
      return { [nomeValor]: inicial, [nomeVariacoes]: variacoes };
    },
    escrever(valores) {
      valor.value = valores[nomeValor] === undefined ? "" : escreverNumero(valores[nomeValor]);
      linhas = [];
      lista.replaceChildren();
      (valores[nomeVariacoes] ?? [undefined]).forEach((v) => criarLinha(v));
      limparAviso();
      atualizar();
    },
  };
}
