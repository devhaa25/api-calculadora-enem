import { montarFormula } from "./formula.js";
import { criarMatriz, criarSistema } from "./grades.js";
import { montarModelo } from "./modelo.js";
import { escreverNumero, lerLista, lerNumero } from "./numeros.js";

const $ = (id) => document.getElementById(id);
const formulario = $("formulario");
let materias = [];
let atual; // { materia, calculo }
let contador = 0;

function criar(tag, atributos = {}, ...filhos) {
  const el = document.createElement(tag);
  for (const [nome, valor] of Object.entries(atributos)) {
    if (nome in el) el[nome] = valor;
    else el.setAttribute(nome, valor);
  }
  el.append(...filhos);
  return el;
}

/* ---------- campos ---------- */

// Cada campo devolve { nome, el, ler, escrever }. ler() devolve undefined se estiver vazio.
function criarCampo(def) {
  const proprios = { quantidades: criarQuantidades, matriz: criarMatriz, sistema: criarSistema };
  if (proprios[def.tipo]) return proprios[def.tipo](def);
  const id = `campo-${++contador}`;

  if (def.tipo === "marcar") {
    const entrada = criar("input", { type: "checkbox", id });
    return {
      nome: def.nome,
      el: criar("div", { className: "marcar largo" }, entrada, criar("label", { htmlFor: id }, def.rotulo)),
      ler: () => entrada.checked,
      escrever: (v) => { entrada.checked = Boolean(v); },
    };
  }

  const entrada = def.tipo === "escolha"
    ? criar("select", { id }, ...def.opcoes.map(([valor, texto]) => criar("option", { value: valor }, texto)))
    : criar("input", { type: "text", id, autocapitalize: "none", spellcheck: false });
  const rotulo = criar("label", { htmlFor: id }, def.rotulo);
  if (def.unidade) rotulo.append(" ", criar("span", { className: "unidade" }, `(${def.unidade})`));
  const aviso = criar("p", { className: "aviso", id: `${id}-aviso`, hidden: true });
  entrada.setAttribute("aria-describedby", aviso.id);
  const largo = def.linha_propria || def.tipo === "lista" || def.nome === "equacao";

  const conversores = { numero: lerNumero, lista: lerLista };
  const converter = conversores[def.tipo] ?? ((t) => t);
  const marcarErro = (mensagem) => {
    aviso.textContent = mensagem;
    aviso.hidden = !mensagem;
    entrada.setAttribute("aria-invalid", String(Boolean(mensagem)));
  };
  entrada.addEventListener("input", () => marcarErro(""));

  return {
    nome: def.nome,
    texto: () => entrada.value,
    el: criar("div", { className: largo ? "campo largo" : "campo" }, rotulo, entrada, aviso),
    ler() {
      const texto = entrada.value.trim();
      try {
        if (!texto && def.obrigatorio) throw new Error("Preencha este campo.");
        marcarErro("");
        return texto ? converter(texto) : undefined;
      } catch (erro) {
        marcarErro(erro.message);
        throw Object.assign(erro, { entrada });
      }
    },
    escrever(v) {
      marcarErro("");
      if (def.tipo === "escolha") entrada.value = v ?? def.opcoes[0][0];
      else if (v === undefined) entrada.value = "";
      else if (Array.isArray(v)) entrada.value = v.map(escreverNumero).join("; ");
      else entrada.value = typeof v === "number" ? escreverNumero(v) : v;
    },
  };
}

function criarQuantidades(def) {
  const linhas = criar("div");
  let itens = [];

  function adicionar(valor = {}) {
    const campos = [
      criarCampo({ nome: "substancia", rotulo: "Substância", tipo: "texto", obrigatorio: true }),
      criarCampo({ nome: "quantidade", rotulo: "Quantidade", tipo: "numero", obrigatorio: true }),
      criarCampo({ nome: "unidade", rotulo: "Unidade", tipo: "escolha", opcoes: [["g", "g"], ["mol", "mol"], ["L", "L (CNTP)"]] }),
    ];
    campos.forEach((c) => c.escrever(valor[c.nome]));
    const remover = criar("button", { type: "button" }, "Remover");
    const linha = criar("div", { className: "linha" }, ...campos.map((c) => c.el), remover);
    const item = { campos, remover };
    remover.addEventListener("click", () => {
      itens = itens.filter((i) => i !== item);
      linha.remove();
      atualizar();
      itens.at(-1).campos[0].el.querySelector("input").focus();
    });
    itens.push(item);
    linhas.append(linha);
    atualizar();
  }
  // Sempre resta ao menos uma linha.
  const atualizar = () => itens.forEach((i) => { i.remover.hidden = itens.length === 1; });

  const mais = criar("button", { type: "button" }, "Adicionar reagente");
  mais.addEventListener("click", () => adicionar());
  return {
    nome: def.nome,
    el: criar("fieldset", { className: "largo" }, criar("legend", {}, def.rotulo), linhas, mais),
    ler: () => itens.map((i) => Object.fromEntries(i.campos.map((c) => [c.nome, c.ler()]))),
    escrever(valores = [{}]) {
      itens = [];
      linhas.replaceChildren();
      valores.forEach(adicionar);
    },
  };
}

/* ---------- resposta ---------- */

function quadroDePunnett({ gametas1, gametas2, quadro }) {
  const cabecalho = criar("tr", {}, criar("td"), ...gametas2.map((g) => criar("th", { scope: "col" }, g)));
  const linhas = quadro.map((linha, i) =>
    criar("tr", {}, criar("th", { scope: "row" }, gametas1[i]), ...linha.map((g) => criar("td", {}, g))));
  return criar("div", { className: "rolagem", tabIndex: 0, role: "region", "aria-label": "Quadro de Punnett" },
    criar("table", {}, criar("thead", {}, cabecalho), criar("tbody", {}, ...linhas)));
}

function tabelaDaMatriz({ matriz, nome_matriz }) {
  const linhas = matriz.map((linha) => criar("tr", {}, ...linha.map((v) => criar("td", {}, ...montarFormula(String(v))))));
  return criar("div", { className: "rolagem", tabIndex: 0, role: "region", "aria-label": nome_matriz },
    criar("table", {}, criar("tbody", {}, ...linhas)));
}

function mostrarResposta(r) {
  const dados = Object.entries(r.dados).map(([k, v]) => `${k} = ${v}`).join("; ");
  const partes = [
    criar("p", { className: "resultado" }, ...montarFormula(r.resultado)),
    criar("p", { className: "dados" }, "Dados: ", ...montarFormula(dados)),
    criar("h3", {}, "Fórmula"),
    criar("p", { className: "texto" }, ...montarFormula(r.formula)),
    criar("h3", {}, "Passo a passo"),
    criar("ol", { className: "passos" }, ...r.passos.map((p) => criar("li", {}, ...montarFormula(p)))),
  ];
  if (r.valores.quadro) partes.push(criar("h3", {}, "Quadro de Punnett"), quadroDePunnett(r.valores));
  if (r.valores.matriz) partes.push(criar("h3", {}, r.valores.nome_matriz), tabelaDaMatriz(r.valores));
  partes.push(criar("h3", {}, "Entenda"), criar("p", { className: "texto" }, ...montarFormula(r.explicacao)));
  $("resposta").replaceChildren(...partes);
}

const mostrarErro = (mensagem) => $("resposta").replaceChildren(criar("p", { className: "erro" }, mensagem));

/* ---------- navegação ---------- */

const endereco = (materia, calculo) => `#${materia.id}/${calculo.rota}`;

function abrir() {
  const [idMateria, rota] = location.hash.slice(1).split("/");
  const materia = materias.find((m) => m.id === idMateria);
  $("inicio").hidden = Boolean(materia);
  $("area").hidden = !materia;
  if (!materia) {
    atual = undefined;
    document.title = "Calculadora Ensino Médio";
    return;
  }
  const calculo = materia.calculos.find((c) => c.rota === rota) ?? materia.calculos[0];
  atual = { materia, calculo };

  $("nome-area").textContent = materia.nome;
  document.title = `${calculo.titulo} | Calculadora Ensino Médio`;
  const link = (texto, destino, ativo) =>
    criar("a", { href: destino, ...(ativo && { "aria-current": "page" }) }, texto);
  const grupos = new Map();
  for (const c of materia.calculos) grupos.set(c.grupo, [...(grupos.get(c.grupo) ?? []), c]);
  $("calculos").replaceChildren(...[...grupos].flatMap(([grupo, calculos]) => [
    criar("h2", {}, grupo),
    ...calculos.map((c) => link(c.titulo, endereco(materia, c), c === calculo)),
  ]));
  $("seletor").replaceChildren(...[...grupos].map(([grupo, calculos]) =>
    criar("optgroup", { label: grupo }, ...calculos.map((c) =>
      criar("option", { value: endereco(materia, c), selected: c === calculo }, c.titulo)))));
  $("seletor").value = endereco(materia, calculo);
  $("titulo").textContent = calculo.titulo;
  $("instrucao").replaceChildren(...montarFormula(calculo.instrucao));
  $("resposta").replaceChildren();
  montarFormulario(calculo);
}

function montarFormulario(calculo) {
  const campos = calculo.campos.map(criarCampo);
  // Campos com "quando" só aparecem para certas opções, como o raio no círculo.
  const atualizarVisiveis = () => calculo.campos.forEach((def, i) => {
    if (!def.quando) return;
    const { campo, valores } = def.quando;
    const escolhido = campos.find((c) => c.nome === campo).ler();
    campos[i].el.hidden = !valores.includes(escolhido);
  });
  const preencher = (valores) => {
    calculo.campos.forEach((def, i) => campos[i].escrever(def.nomes ? valores : valores[def.nome] ?? def.padrao));
    atualizarVisiveis();
    atualizarModelo();
  };

  // A fórmula acompanha a digitação e destaca a letra do campo em uso.
  let emFoco;
  const destacar = () => {
    for (const el of $("modelo").querySelectorAll("[data-campo]")) el.classList.toggle("foco", el.dataset.campo === emFoco);
  };
  function atualizarModelo() {
    if (!calculo.modelo) return;
    const texto = (nome) => campos.find((c) => c.nome === nome).texto();
    const tipoDe = (nome) => calculo.campos.find((c) => c.nome === nome).tipo;
    $("modelo").replaceChildren(...montarModelo(calculo.modelo, texto, tipoDe));
    destacar();
  }
  $("modelo").hidden = !calculo.modelo;
  formulario.oninput = atualizarModelo;
  formulario.onchange = () => { atualizarVisiveis(); atualizarModelo(); };
  campos.forEach((c) => {
    c.el.addEventListener("focusin", () => { emFoco = c.nome; destacar(); });
    c.el.addEventListener("focusout", () => { emFoco = undefined; destacar(); });
  });
  const calcular = criar("button", { type: "submit" }, "Calcular");
  const exemplo = criar("button", { type: "button" }, "Ver exemplo");
  const limpar = criar("button", { type: "button" }, "Limpar");
  exemplo.addEventListener("click", () => { preencher(calculo.exemplo); formulario.requestSubmit(); });
  limpar.addEventListener("click", () => { preencher({}); $("resposta").replaceChildren(); });
  formulario.replaceChildren(...campos.map((c) => c.el), criar("div", { className: "botoes largo" }, calcular, exemplo, limpar));
  preencher({});
  formulario.onsubmit = (evento) => {
    evento.preventDefault();
    enviar(campos, calcular);
  };
}

async function enviar(campos, botao) {
  const pedido = atual;
  const corpo = {};
  let primeiroErro;
  for (const campo of campos.filter((c) => !c.el.hidden)) {
    try {
      const lido = campo.ler();
      // O sistema linear preenche dois dados de uma vez e por isso não tem nome.
      if (campo.nome) corpo[campo.nome] = lido;
      else Object.assign(corpo, lido);
    } catch (erro) {
      primeiroErro ??= erro.entrada;
    }
  }
  if (primeiroErro) {
    $("resposta").replaceChildren();
    primeiroErro.focus();
    return;
  }

  botao.disabled = true;
  try {
    const r = await fetch(`/${pedido.materia.id}/${pedido.calculo.rota}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(corpo),
    });
    const conteudo = await r.json();
    if (pedido !== atual) return; // o aluno já trocou de cálculo
    if (r.ok) mostrarResposta(conteudo);
    else mostrarErro(conteudo.erro ?? "Não foi possível calcular. Confira os dados.");
  } catch {
    if (pedido === atual) mostrarErro("Não foi possível falar com o servidor. Verifique se ele está ligado e tente de novo.");
  } finally {
    botao.disabled = false;
  }
}

$("seletor").addEventListener("change", (e) => { location.hash = e.target.value; });
addEventListener("hashchange", abrir);
try {
  materias = await (await fetch("calculos.json")).json();
  $("areas").replaceChildren(...materias.map((m) =>
    criar("a", { href: endereco(m, m.calculos[0]) }, criar("strong", {}, m.sigla), criar("span", {}, m.nome))));
  abrir();
} catch {
  $("falha").textContent = "Não foi possível carregar a calculadora. Atualize a página.";
}
