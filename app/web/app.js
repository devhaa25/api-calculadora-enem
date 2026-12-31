import { montarAnimacao } from "./animacao.js";
import { arredondar, arredondarFim } from "./arredondar.js";
import { criarConjuntos } from "./conjuntos.js";
import { criarDivisao } from "./divisao.js";
import { montarFormula } from "./formula.js";
import { desenharGenerico, desenharGrafico } from "./graficos.js";
import { criarMatriz, criarParDeMatrizes, criarSistema } from "./grades.js";
import { criarLista } from "./lista.js";
import { montarModelo } from "./modelo.js";
import { escreverNumero, lerLista, lerNumero } from "./numeros.js";
import { criarEstatistica } from "./estatistica.js";
import { criarPainel } from "./explorar.js";
import { criarFormulaPreenchivel } from "./preencher.js";
import { criarProporcao } from "./proporcao.js";
import { criarVariacoes } from "./variacoes.js";
import { criarPolinomio } from "./polinomio.js";
import { subscreverResposta, subscreverTextos } from "./quimica.js";
import { escolhaPrincipal, montarSumario } from "./sumario.js";
import { criarTabela } from "./tabela.js";
import { ehNome, nomearResposta, separarLinhas } from "./variavel.js";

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
  const proprios = { quantidades: criarQuantidades, matriz: criarMatriz, par_de_matrizes: criarParDeMatrizes, sistema: criarSistema, proporcao: criarProporcao, divisao: criarDivisao, variacoes: criarVariacoes, polinomio: criarPolinomio, tabela: criarTabela, conjuntos: criarConjuntos, estatistica: criarEstatistica };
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
  const largo = def.linha_propria || def.botoes || def.tipo === "lista" || def.nome === "equacao";

  // Opções de "botoes" ficam ao lado da lista, e não dentro dela, como a relação de Euler entre os sólidos.
  // Clicado, o botão vira "Voltar".
  let botaoAtivo;
  let ultimaOpcao;
  const botoes = (def.botoes ?? []).map(([valor, texto]) => {
    const botao = criar("button", { type: "button", value: valor }, texto);
    botao.addEventListener("click", () => {
      ativar(botaoAtivo === valor ? undefined : valor);
      $("resposta").replaceChildren();
      botao.dispatchEvent(new Event("change", { bubbles: true }));
    });
    return botao;
  });
  // Com um botão ativo, a lista some. Desligá-lo volta à opção que estava escolhida.
  function ativar(valor) {
    if (valor && !botaoAtivo) ultimaOpcao = entrada.value;
    if (valor) entrada.selectedIndex = -1;
    else if (botaoAtivo) entrada.value = ultimaOpcao;
    botaoAtivo = valor;
    rotulo.hidden = entrada.hidden = Boolean(valor);
    botoes.forEach((b, i) => { b.textContent = b.value === valor ? "← Voltar" : def.botoes[i][1]; });
  }
  if (botoes.length) {
    ativar(undefined);
    entrada.addEventListener("change", () => {
      ultimaOpcao = entrada.value;
      ativar(undefined);
    });
  }
  const textoAtual = () => botaoAtivo ?? entrada.value;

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
    texto: textoAtual,
    simbolos: [def.simbolo ?? []].flat(),
    nomeDado,
    recusar(mensagem) {
      marcarErro(mensagem);
      entrada.focus();
    },
    el: criar("div", { className: largo ? "campo largo" : "campo" }, rotulo,
      ...(botoes.length ? [criar("div", { className: "com-botoes" }, entrada, ...botoes)] : [entrada]), aviso),
    ler() {
      const texto = textoAtual().trim();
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
      if (def.tipo === "escolha") {
        const noBotao = botoes.some((b) => b.value === v);
        if (!noBotao) entrada.value = ultimaOpcao = v ?? def.opcoes[0][0];
        if (botoes.length) ativar(noBotao ? v : undefined);
      }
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

// A matriz do resultado, desenhada entre parênteses: A + B = (…).
function matrizDoResultado({ matriz, nome_matriz }) {
  const numeros = matriz.map((linha) => linha.map((v) => arredondar(String(v))));
  return criar("div", { className: "matriz-do-resultado", tabIndex: 0, role: "region", "aria-label": `Matriz ${nome_matriz}` },
    criar("span", {}, ...montarFormula(`${nome_matriz} =`)),
    criar("table", { className: "matriz" }, criar("tbody", {}, ...numeros.map((linha) =>
      criar("tr", {}, ...linha.map(({ texto }) => criar("td", {}, ...montarFormula(texto))))))),
    ...(numeros.flat().some((n) => n.mudou) ? [criar("span", { className: "arredondado" }, "arredondado")] : []));
}

// No formato simples, cada resultado e cada fórmula ficam em uma linha, e os dados digitados não são repetidos.
// Aviso discreto ao lado do valor que perdeu casas decimais.
const avisoArredondado = () => criar("span", { className: "arredondado", title: "O valor foi arredondado para até 2 casas decimais." }, "arredondado");

// Os resultados com π começam em π, e um botão troca para decimal.
function blocoResultado(r, simples, exato) {
  const bloco = criar("div");
  const desenhar = (emDecimal) => {
    const texto = emDecimal ? r.resultado_decimal : r.resultado;
    bloco.replaceChildren(...(simples ? separarLinhas(texto) : [texto]).map((linha) => {
      const { texto: curto, mudou } = exato ? { texto: linha, mudou: false } : arredondar(linha);
      return criar("p", { className: "resultado" }, ...montarFormula(curto), ...(mudou ? [avisoArredondado()] : []));
    }));
    if (!r.resultado_decimal) return;
    const botao = criar("button", { type: "button", className: "trocar-pi" }, emDecimal ? "Ver em π" : "Ver em decimal");
    botao.addEventListener("click", () => {
      desenhar(!emDecimal);
      bloco.querySelector("button").focus();
    });
    bloco.append(botao);
  };
  desenhar(false);
  return bloco;
}

// O valor depois de cada aumento ou desconto.
function tabelaDeEtapas(etapas) {
  return criar("table", { className: "etapas" }, criar("tbody", {}, ...etapas.map(([nome, valor]) =>
    criar("tr", {}, criar("th", { scope: "row" }, nome), criar("td", {}, valor)))));
}

// exato: o cálculo tem "sem_arredondar" no catálogo, porque todos os algarismos fazem parte da resposta (notação científica).
function mostrarResposta(r, simples, grafico, exato = false) {
  const linhas = (texto, className) => (simples ? separarLinhas(texto) : [texto])
    .map((linha) => criar("p", { className }, ...montarFormula(linha)));
  const dados = Object.entries(r.dados).map(([k, v]) => `${k} = ${v}`).join("; ");
  // Em conjuntos, o diagrama é a resposta: a lista só aparece quando ele não é desenhado (5 ou 6 conjuntos).
  const { legenda } = r.valores;
  const partes = legenda ? [
    ...(grafico?.querySelector("svg") ? [] : [blocoResultado(r, simples, exato)]),
    ...(grafico ? [grafico] : []),
  ] : [
    // Nas operações com matrizes, a matriz desenhada é o próprio resultado.
    ...(r.valores.matriz && r.valores.determinante === undefined ? [] : [blocoResultado(r, simples, exato)]),
    ...(r.valores.matriz ? [matrizDoResultado(r.valores)] : []),
    ...(simples ? [] : [criar("p", { className: "dados" }, "Dados: ", ...montarFormula(dados))]),
    ...(grafico ? [grafico] : []),
    ...(r.valores.etapas ? [tabelaDeEtapas(r.valores.etapas)] : []),
    criar("h3", {}, "Fórmula"),
    ...linhas(r.formula, "texto"),
  ];
  if (legenda) {
    partes.push(criar("h3", {}, "Legenda"),
      ...legenda.map(([simbolo, texto]) => criar("p", { className: "texto" }, criar("strong", {}, `${simbolo}:`), ` ${texto}`)));
  } else {
    partes.push(criar("h3", {}, "Passo a passo"),
      criar("ol", { className: "passos" }, ...r.passos.map((p) => criar("li", {}, ...montarFormula(exato ? p : arredondarFim(p))))));
  }
  if (r.valores.quadro) partes.push(criar("h3", {}, "Quadro de Punnett"), quadroDePunnett(r.valores));
  if (!legenda) partes.push(criar("h3", {}, "Entenda"), criar("p", { className: "texto" }, ...montarFormula(r.explicacao)));
  $("resposta").replaceChildren(...partes);
}

const mostrarErro = (mensagem) => $("resposta").replaceChildren(criar("p", { className: "erro" }, mensagem));

/* ---------- navegação ---------- */

const endereco = (materia, calculo) => `#${materia.id}/${calculo.rota}`;

function abrir() {
  // #matéria/cálculo/opção; a opção é a do seletor principal, como em #matematica/geometria-plana/losango.
  const [idMateria, rota, opcao] = location.hash.slice(1).split("/");
  const materia = materias.find((m) => m.id === idMateria);
  const noSumario = idMateria === "sumario";
  $("inicio").hidden = Boolean(materia) || noSumario;
  $("area").hidden = !materia;
  $("sumario").hidden = !noSumario;
  if (!materia) {
    atual = undefined;
    document.title = noSumario ? "Sumário | Calculadora ENEM" : "Calculadora ENEM";
    return;
  }
  const calculo = materia.calculos.find((c) => c.rota === rota) ?? materia.calculos[0];
  atual = { materia, calculo };

  $("nome-area").textContent = materia.nome;
  document.title = `${calculo.titulo} | Calculadora ENEM`;
  const link = (texto, destino, ativo) =>
    criar("a", { href: destino, ...(ativo && { "aria-current": "page" }) }, texto);
  const grupos = new Map();
  for (const c of materia.calculos) grupos.set(c.grupo, [...(grupos.get(c.grupo) ?? []), c]);
  // Nomes longos do ENEM aparecem encurtados; o completo fica ao passar o mouse.
  const curto = (grupo) => materia.nomes_curtos?.[grupo] ?? grupo;
  // Cada grupo é uma pasta. Com o mesmo "name", o navegador fecha uma ao abrir outra.
  $("calculos").replaceChildren(...[...grupos].map(([grupo, calculos]) => {
    const pasta = criar("details", { className: "pasta", open: calculos.includes(calculo) },
      criar("summary", { title: grupo }, criar("span", {}, curto(grupo)), criar("span", { className: "quantos", title: `${calculos.length} ${calculos.length === 1 ? "cálculo" : "cálculos"}` }, calculos.length)),
      ...calculos.map((c) => link(c.titulo, endereco(materia, c), c === calculo)));
    pasta.setAttribute("name", "pastas");
    pasta.classList.toggle("atual", calculos.includes(calculo));
    return pasta;
  }));
  $("seletor").replaceChildren(...[...grupos].map(([grupo, calculos]) =>
    criar("optgroup", { label: curto(grupo) }, ...calculos.map((c) =>
      criar("option", { value: endereco(materia, c), selected: c === calculo }, c.animacao ? `${c.titulo} (vídeo)` : c.titulo)))));
  $("seletor").value = endereco(materia, calculo);
  // Anterior e próximo, na ordem do sumário.
  const ordem = [...grupos.values()].flat();
  const lugar = ordem.indexOf(calculo);
  const vizinho = (outro, rotulo, classe) => outro
    ? [criar("a", { href: endereco(materia, outro), className: classe }, criar("small", {}, rotulo), criar("strong", {}, outro.titulo))] : [];
  $("vizinhos").replaceChildren(...vizinho(ordem[lugar - 1], "← Anterior", "anterior"), ...vizinho(ordem[lugar + 1], "Próximo →", "proximo"));
  $("titulo").textContent = calculo.titulo;
  $("resposta").replaceChildren();
  montarFormulario(calculo, opcao);
}

function montarFormulario(calculo, opcao) {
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
    seguirEquacao();
    atualizarVisiveis();
    atualizarModelo();
    atualizarTextos();
    atualizarGenerico();
    atualizarAnimacao();
  };
  // Listas com um espaço para cada substância da equação química.
  const seguirEquacao = () => calculo.campos.forEach((def, i) => {
    if (def.da_equacao) campos[i].seguirEquacao(campos.find((c) => c.nome === def.da_equacao));
  });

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
  // Algumas opções trazem os próprios textos em "por_opcao", como a relação de Euler entre os sólidos.
  const textos = () => ({ ...calculo, ...calculo.por_opcao?.opcoes[valorDe(calculo.por_opcao.campo)] });
  const atualizarTextos = () => {
    const { titulo, introducao = [], instrucao, sem_dica_de_nome: semDica } = textos();
    $("titulo").textContent = titulo;
    $("introducao").hidden = !introducao.length;
    $("introducao").replaceChildren(...introducao.map(([termo, texto]) =>
      criar("p", {}, criar("strong", {}, termo), " ", ...montarFormula(texto))));
    const aceitaNome = !semDica && calculo.campos.some((def, i) => def.simbolo && !campos[i].el.hidden);
    $("instrucao").replaceChildren(
      ...montarFormula(instrucao, { trocar: () => [criar("strong", {}, comVariavel?.variavel() ?? "x")] }),
      aceitaNome ? "\nNo valor que você procura, você também pode digitar um nome, como x." : "");
  };
  // O vídeo pode valer só para algumas opções, como a prova de Pitágoras.
  $("animacao").replaceChildren(...(calculo.animacao ? [montarAnimacao(calculo.animacao)] : []));
  const atualizarAnimacao = () => {
    const quando = calculo.animacao?.quando;
    $("animacao").hidden = !calculo.animacao || Boolean(quando && !quando.valores.includes(valorDe(quando.campo)));
  };
  formulario.oninput = () => { seguirEquacao(); atualizarModelo(); atualizarTextos(); };
  // O painel "E se…?" parte dos valores da última conta: ele some quando o aluno muda o formulário.
  formulario.onchange = () => { $("explorar").replaceChildren(); atualizarVisiveis(); atualizarModelo(); atualizarTextos(); atualizarGenerico(); atualizarAnimacao(); };
  campos.forEach((c) => {
    c.el.addEventListener("focusin", () => { emFoco = c.nome; destacar(); });
    c.el.addEventListener("focusout", () => { emFoco = undefined; destacar(); });
  });
  const calcular = criar("button", { type: "submit" }, "Calcular");
  const exemplo = criar("button", { type: "button" }, "Ver exemplo");
  const limpar = criar("button", { type: "button" }, "Limpar");
  exemplo.addEventListener("click", () => {
    // Um exemplo próprio para a opção escolhida, quando houver.
    let exemplo = calculo.exemplos;
    while (exemplo?.opcoes) exemplo = exemplo.opcoes[valorDe(exemplo.campo)];
    preencher(exemplo ?? calculo.exemplo);
    formulario.requestSubmit();
  });
  limpar.addEventListener("click", () => { preencher({}); $("resposta").replaceChildren(); });
  // O desenho com as letras acompanha a opção escolhida.
  const moldura = criar("div", { className: "largo" });
  let modoDesenhado;
  function atualizarGenerico() {
    const modo = calculo.modelo?.campo && valorDe(calculo.modelo.campo);
    if (moldura.hasChildNodes() && modo === modoDesenhado) return;
    modoDesenhado = modo;
    const desenho = desenharGenerico(calculo.rota, modo);
    moldura.replaceChildren(...(desenho ? [desenho] : []));
    moldura.hidden = !desenho;
  }
  // Ele fica logo depois da escolha de que depende, ou no começo.
  const foraDaFormula = campos.filter((c) => !naFormula.includes(c));
  const posicao = foraDaFormula.findIndex((c) => c.nome && c.nome === calculo.modelo?.campo) + 1;
  const elementos = foraDaFormula.map((c) => c.el);
  elementos.splice(posicao, 0, moldura);
  formulario.replaceChildren(...elementos,
    ...(preenchivel ? [preenchivel.el] : []), criar("div", { className: "botoes largo" }, calcular, exemplo, limpar));
  const escolha = escolhaPrincipal(calculo);
  const existe = [...(escolha?.opcoes ?? []), ...(escolha?.botoes ?? [])].some(([valor]) => valor === opcao);
  preencher(existe ? { [escolha.nome]: opcao } : {});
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
  $("resposta").style.minHeight = "";
  const deuCerto = await calcularEMostrar(pedido, corpo, nomeados);
  botao.disabled = false;
  if (pedido !== atual) return;
  const painel = deuCerto && criarPainel(pedido.calculo.rota, corpo, letrasDe(visiveis, pedido.calculo),
    refazerAoMudar(pedido, corpo, nomeados, visiveis));
  $("explorar").replaceChildren(...(painel ? [painel] : []));
}

// { campo: letra }: a da fórmula em que o aluno digita ou, sem ela, o rótulo do campo.
function letrasDe(campos, calculo) {
  return Object.fromEntries(campos.filter((c) => c.nome).map((c) => {
    const def = calculo.campos.find((d) => d.nome === c.nome);
    return [c.nome, c.entrada?.placeholder || def.rotulo];
  }));
}

// Cada movimento do painel muda o campo do formulário e refaz a conta. Só um pedido por vez vai ao servidor:
// enquanto ele não volta, vale apenas o último movimento.
function refazerAoMudar(pedido, corpo, nomeados, campos) {
  let ocupado = false;
  let mudou = false;
  return async (nome, valor) => {
    corpo[nome] = valor;
    const campo = campos.find((c) => c.nome === nome);
    campo.escrever(valor);
    campo.entrada.dispatchEvent(new Event("input", { bubbles: true }));
    mudou = true;
    if (ocupado) return;
    ocupado = true;
    // A altura fica reservada, para a página não pular se a resposta encolher.
    $("resposta").style.minHeight = `${$("resposta").offsetHeight}px`;
    while (mudou && pedido === atual) {
      mudou = false;
      await calcularEMostrar(pedido, corpo, nomeados);
    }
    ocupado = false;
  };
}

// Devolve true quando a API respondeu com um resultado.
async function calcularEMostrar(pedido, corpo, nomeados) {
  try {
    const r = await fetch(`/${pedido.materia.id}/${pedido.calculo.rota}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(corpo),
    });
    const conteudo = await r.json();
    if (pedido !== atual) return false; // o aluno já trocou de cálculo
    if (r.ok) {
      const grafico = desenharGrafico(pedido.calculo.rota, corpo, conteudo.valores);
      const emQuimica = pedido.materia.id === "quimica";
      const resposta = nomearResposta(conteudo, nomeados);
      mostrarResposta(emQuimica ? subscreverResposta(resposta) : resposta, pedido.calculo.formato === "simples",
        emQuimica && grafico ? subscreverTextos(grafico) : grafico, pedido.calculo.sem_arredondar);
      return true;
    }
    mostrarErro(conteudo.erro ?? "Não foi possível calcular. Confira os dados.");
  } catch {
    if (pedido === atual) mostrarErro("Não foi possível falar com o servidor. Verifique se ele está ligado e tente de novo.");
  }
  return false;
}

$("seletor").addEventListener("change", (e) => { location.hash = e.target.value; });
addEventListener("hashchange", abrir);
try {
  materias = await (await fetch("calculos.json")).json();
  $("areas").replaceChildren(...materias.map((m) =>
    criar("a", { href: endereco(m, m.calculos[0]) }, criar("strong", {}, m.sigla), criar("span", {}, m.nome))));
  montarSumario(materias, { busca: $("procurar"), atalhos: $("atalhos"), contagem: $("contagem"), lista: $("capitulos") });
  abrir();
} catch {
  $("falha").textContent = "Não foi possível carregar a calculadora. Atualize a página.";
}
