import { criarDivisao } from "./divisao.js";
import { montarFormula } from "./formula.js";
import { criarMatriz, criarSistema } from "./grades.js";
import { criarLista } from "./lista.js";
import { montarModelo } from "./modelo.js";
import { escreverNumero, lerLista, lerNumero } from "./numeros.js";
import { criarFormulaPreenchivel } from "./preencher.js";
import { criarProporcao } from "./proporcao.js";
import { ehNome, nomearResposta } from "./variavel.js";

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
  const proprios = { quantidades: criarQuantidades, matriz: criarMatriz, sistema: criarSistema, proporcao: criarProporcao, divisao: criarDivisao };
  if (proprios[def.tipo]) return proprios[def.tipo](def);
  if (def.itens) return criarLista(def);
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
  // Só os campos com "simbolo" podem ser o valor procurado e receber um nome no lugar do número.
  const nomeDado = () => (def.simbolo && ehNome(entrada.value) ? entrada.value.trim() : undefined);
  const marcarErro = (mensagem) => {
    aviso.textContent = mensagem;
    aviso.hidden = !mensagem;
    entrada.setAttribute("aria-invalid", String(Boolean(mensagem)));
  };
  entrada.addEventListener("input", () => marcarErro(""));

  return {
    nome: def.nome,
    entrada,
    aviso,
    texto: () => entrada.value,
    simbolos: [def.simbolo ?? []].flat(),
    nomeDado,
    recusar(mensagem) {
      marcarErro(mensagem);
      entrada.focus();
    },
    el: criar("div", { className: largo ? "campo largo" : "campo" }, rotulo, entrada, aviso),
    ler() {
      const texto = entrada.value.trim();
      try {
        if (!texto && def.obrigatorio) throw new Error("Preencha este campo.");
        marcarErro("");
        if (nomeDado()) return undefined;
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

// No formato simples, cada resultado e cada fórmula ficam em uma linha, e os dados digitados não são repetidos.
function mostrarResposta(r, simples) {
  const linhas = (texto, className) => (simples ? texto.split("; ") : [texto])
    .map((linha) => criar("p", { className }, ...montarFormula(linha)));
  const dados = Object.entries(r.dados).map(([k, v]) => `${k} = ${v}`).join("; ");
  const partes = [
    ...linhas(r.resultado, "resultado"),
    ...(simples ? [] : [criar("p", { className: "dados" }, "Dados: ", ...montarFormula(dados))]),
    criar("h3", {}, "Fórmula"),
    ...linhas(r.formula, "texto"),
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
  $("introducao").hidden = !calculo.introducao;
  $("introducao").replaceChildren(...(calculo.introducao ?? []).map(([termo, texto]) =>
    criar("p", {}, criar("strong", {}, termo), " ", ...montarFormula(texto))));
  $("resposta").replaceChildren();
  montarFormulario(calculo);
}

function montarFormulario(calculo) {
  const campos = calculo.campos.map(criarCampo);
  // Campos com "quando" só aparecem para certas opções, como o raio no círculo.
  const valorDe = (nome) => campos.find((c) => c.nome === nome).ler();
  const atualizarVisiveis = () => calculo.campos.forEach((def, i) => {
    if (def.quantidade) campos[i].ajustar(def.quantidade.valores[valorDe(def.quantidade.campo)]);
    if (def.acompanha) campos[i].ajustar(valorDe(def.acompanha));
    if (!def.quando) return;
    const { campo, valores } = def.quando;
    campos[i].el.hidden = !valores.includes(valorDe(campo));
  });
  const preencher = (valores) => {
    calculo.campos.forEach((def, i) => campos[i].escrever(def.nomes ? valores : valores[def.nome] ?? def.padrao));
    atualizarVisiveis();
    atualizarModelo();
    atualizarInstrucao();
  };

  // Com "na_formula", os números são digitados na própria fórmula, e não em caixas abaixo dela.
  const naFormula = campos.filter((c, i) => calculo.na_formula && calculo.campos[i].tipo === "numero");
  const preenchivel = naFormula.length && criarFormulaPreenchivel(calculo, campos, naFormula);

  // A fórmula acompanha a digitação e destaca a letra do campo em uso.
  let emFoco;
  const destacar = () => {
    for (const el of $("modelo").querySelectorAll("[data-campo]")) el.classList.toggle("foco", el.dataset.campo === emFoco);
  };
  function atualizarModelo() {
    if (preenchivel) preenchivel.atualizar();
    if (preenchivel || !calculo.modelo) return;
    const texto = (nome) => campos.find((c) => c.nome === nome).texto();
    const tipoDe = (nome) => calculo.campos.find((c) => c.nome === nome).tipo;
    $("modelo").replaceChildren(...montarModelo(calculo.modelo, texto, tipoDe));
    destacar();
  }
  $("modelo").hidden = !calculo.modelo || Boolean(preenchivel);
  // {variavel}, na instrução, acompanha o nome que o aluno dá à incógnita.
  const comVariavel = campos.find((c) => c.variavel);
  const atualizarInstrucao = () => $("instrucao").replaceChildren(
    ...montarFormula(calculo.instrucao, { trocar: () => [criar("strong", {}, comVariavel?.variavel() ?? "x")] }),
    calculo.campos.some((c) => c.simbolo) ? "\nNo valor que você procura, você também pode digitar um nome, como x." : "");
  formulario.oninput = () => { atualizarModelo(); atualizarInstrucao(); };
  formulario.onchange = () => { atualizarVisiveis(); atualizarModelo(); };
  campos.forEach((c) => {
    c.el.addEventListener("focusin", () => { emFoco = c.nome; destacar(); });
    c.el.addEventListener("focusout", () => { emFoco = undefined; destacar(); });
  });
  const calcular = criar("button", { type: "submit" }, "Calcular");
  const exemplo = criar("button", { type: "button" }, "Ver exemplo");
  const limpar = criar("button", { type: "button" }, "Limpar");
  exemplo.addEventListener("click", () => {
    // Um exemplo próprio para a opção escolhida, quando houver.
    const { campo, opcoes } = calculo.exemplos ?? {};
    preencher((campo && opcoes[valorDe(campo)]) ?? calculo.exemplo);
    formulario.requestSubmit();
  });
  limpar.addEventListener("click", () => { preencher({}); $("resposta").replaceChildren(); });
  formulario.replaceChildren(...campos.filter((c) => !naFormula.includes(c)).map((c) => c.el),
    ...(preenchivel ? [preenchivel.el] : []), criar("div", { className: "botoes largo" }, calcular, exemplo, limpar));
  preencher({});
  formulario.onsubmit = (evento) => {
    evento.preventDefault();
    enviar(campos, calcular);
  };
}

// Dois valores não podem ter o mesmo nome, nem o de um símbolo que já aparece na conta.
function nomeRepetido(campos) {
  return campos.find((c) => c.nomeDado?.() && campos.some((outro) => outro !== c
    && (outro.nomeDado?.() === c.nomeDado() || outro.simbolos?.includes(c.nomeDado()))));
}

async function enviar(campos, botao) {
  const pedido = atual;
  const corpo = {};
  let primeiroErro;
  const visiveis = campos.filter((c) => !c.el.hidden);
  for (const campo of visiveis) {
    try {
      const lido = campo.ler();
      // Alguns campos, como o sistema linear, preenchem vários dados de uma vez e por isso não têm nome.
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
  const repetido = nomeRepetido(visiveis);
  if (repetido) {
    $("resposta").replaceChildren();
    repetido.recusar(`Escolha outro nome: ${repetido.nomeDado()} já é usado nesta conta.`);
    return;
  }
  const nomeados = visiveis.filter((c) => c.nomeDado?.()).map((c) => ({ simbolos: c.simbolos, nome: c.nomeDado() }));

  botao.disabled = true;
  try {
    const r = await fetch(`/${pedido.materia.id}/${pedido.calculo.rota}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(corpo),
    });
    const conteudo = await r.json();
    if (pedido !== atual) return; // o aluno já trocou de cálculo
    if (r.ok) mostrarResposta(nomearResposta(conteudo, nomeados), pedido.calculo.formato === "simples");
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
