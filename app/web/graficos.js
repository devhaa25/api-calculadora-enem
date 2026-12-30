// Gráficos mostrados abaixo do resultado, em SVG puro. As contas ficam em desenhos.js.
import { montarFormula } from "./formula.js";
import { curto, diagrama, distribuir, escreverConjunto, figura, graficoDeLinhas, limites, parabola, rotular } from "./desenhos.js";
import { ROTAS_DE_FUNCOES, funcao } from "./funcoes.js";

let contador = 0;

function svg(tag, atributos = {}, ...filhos) {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [nome, valor] of Object.entries(atributos)) if (valor !== undefined) el.setAttribute(nome, valor);
  el.append(...filhos);
  return el;
}

function criar(tag, classe, ...filhos) {
  const el = document.createElement(tag);
  if (classe) el.className = classe;
  el.append(...filhos);
  return el;
}

// Em telas estreitas, o quadro tem menos unidades: assim as letras não encolhem junto com o desenho.
const telaEstreita = () => matchMedia("(max-width: 46rem)").matches;

const quadro = (largura, altura, descricao, ...filhos) =>
  svg("svg", { viewBox: `0 0 ${largura} ${altura}`, role: "img", "aria-label": descricao }, ...filhos);

/* ---------- 2º grau ---------- */

function desenharParabola(corpo, valores) {
  const [L, A, margem] = telaEstreita() ? [360, 290, 10] : [600, 380, 14];
  const g = parabola(corpo, valores);
  const px = (x) => margem + ((x - g.x[0]) / (g.x[1] - g.x[0])) * (L - 2 * margem);
  const py = (y) => A - margem - ((y - g.y[0]) / (g.y[1] - g.y[0])) * (A - 2 * margem);
  const ponto = ([x, y]) => `${px(x)} ${py(y)}`;
  const [ox, oy] = [px(0), py(0)];

  // Os nomes dos pontos vêm primeiro; um número do eixo que os cobriria não é escrito.
  const ocupados = [];
  const cabe = (x, y, texto, tamanho = 8) => {
    const caixa = [x - (texto.length * tamanho) / 2 - 3, y - 14, x + (texto.length * tamanho) / 2 + 3, y + 4];
    if (caixa[0] < 0 || caixa[2] > L || caixa[1] < 0 || caixa[3] > A) return false;
    if (ocupados.some((o) => caixa[0] < o[2] && caixa[2] > o[0] && caixa[1] < o[3] && caixa[3] > o[1])) return false;
    ocupados.push(caixa);
    return true;
  };

  const paraCima = corpo.a > 0;
  const nomes = [];
  const sinais = g.pontos.map((p) => {
    const [x, y] = [px(p.x), py(p.y)];
    const fora = p.tipo === "raiz" ? Math.sign(p.x - valores.vertice[0]) * 18 : p.tipo === "corte" ? (p.x >= valores.vertice[0] ? 18 : -18) : 0;
    const abaixo = p.tipo === "vertice" ? paraCima : !paraCima;
    const tentativas = [[fora, abaixo ? 24 : -12], [fora, abaixo ? -12 : 24], [22, 5], [-22, 5]];
    const [dx, dy] = tentativas.find(([a, b]) => cabe(x + a, y + b, p.nome, 9)) ?? tentativas[0];
    nomes.push(svg("text", { x: x + dx, y: y + dy, class: "nome" }, p.nome));
    if (p.tipo === "vertice") return svg("path", { d: `M${x} ${y - 7}l7 7-7 7-7-7z`, class: "ponto" });
    return svg("circle", { cx: x, cy: y, r: 5.5, class: p.tipo === "corte" ? "ponto vazado" : "ponto" });
  });

  const numeros = [];
  const grade = [];
  for (const x of g.marcasX) {
    grade.push(svg("path", { d: `M${px(x)} ${margem}V${A - margem}` }));
    const texto = rotular(x);
    const y = oy + 18 > A ? oy - 8 : oy + 18;
    if (x !== 0 && cabe(px(x), y, texto)) numeros.push(svg("text", { x: px(x), y }, texto));
  }
  for (const y of g.marcasY) {
    grade.push(svg("path", { d: `M${margem} ${py(y)}H${L - margem}` }));
    const texto = rotular(y);
    const largura = texto.length * 8;
    const x = ox - largura / 2 - 8 < 4 ? ox + largura / 2 + 8 : ox - largura / 2 - 8;
    if (y !== 0 && cabe(x, py(y) + 5, texto)) numeros.push(svg("text", { x, y: py(y) + 5 }, texto));
  }

  const [inicio, controle, fim] = g.curva;
  const coordenadas = (p) => `(${curto(p.x)}; ${curto(p.y)})`;
  const explicacoes = { raiz: "raiz", vertice: "vértice", corte: "corte no eixo y" };
  const legenda = g.pontos.map((p) => {
    const papeis = [explicacoes[p.tipo], p.tambem, p.corte && p.tipo !== "corte" && "corte no eixo y"].filter(Boolean);
    return [p.nome, `${coordenadas(p)}: ${new Intl.ListFormat("pt-BR").format(papeis)}`];
  });
  if (!valores.raizes.length) legenda.push(["Sem raízes reais:", "a curva não toca o eixo x"]);
  const imagem = quadro(L, A, `Parábola com a abertura para ${paraCima ? "cima" : "baixo"}. ${legenda.map((l) => l.join(" ")).join("; ")}.`,
    svg("g", { class: "malha" }, ...grade),
    svg("path", { d: `M${margem} ${oy}H${L - margem}M${ox} ${margem}V${A - margem}`, class: "eixo" }),
    svg("path", { d: `M${ponto(inicio)}Q${ponto(controle)} ${ponto(fim)}`, class: "curva" }),
    svg("g", { class: "numeros" }, ...numeros), ...sinais, ...nomes);
  return criar("figure", "grafico", imagem, criar("figcaption", "",
    ...legenda.flatMap(([nome, texto], i) => [i ? "; " : "", criar("strong", "", nome), ` ${texto}`])));
}

/* ---------- funções ---------- */

const TRACOS = ["curva", "curva segunda", "curva terceira"];
const amostra = (classe) => svg("svg", { viewBox: "0 0 34 10", class: "amostra", "aria-hidden": "true" }, svg("path", { d: "M1 5H33", class: classe }));

function desenharFuncao(rota, corpo, valores) {
  const [L, A, margem] = telaEstreita() ? [360, 290, 10] : [600, 380, 14];
  const g = funcao(rota, corpo, valores, (L - 2 * margem) / (A - 2 * margem));
  if (!g) return undefined;
  const px = (x) => margem + ((x - g.x[0]) / (g.x[1] - g.x[0])) * (L - 2 * margem);
  const py = (y) => A - margem - ((y - g.y[0]) / (g.y[1] - g.y[0])) * (A - 2 * margem);
  const dentro = (v, [a, b]) => v >= a && v <= b;
  const prender = (v, fim) => Math.min(fim - margem, Math.max(margem, v));
  // Se um eixo ficar fora do quadro, os números dele vão para a borda.
  const [ox, oy] = [prender(px(0), L), prender(py(0), A)];

  const ocupados = g.pontos.map((p) => [px(p.x) - 6, py(p.y) - 6, px(p.x) + 6, py(p.y) + 4]);
  // Pontos a cada 4 unidades ao longo das curvas, para os nomes não ficarem em cima delas.
  // Nomes dos eixos, no fim de cada um.
  const [eixoX, eixoY] = g.nomesDosEixos ?? [];
  const nomesDosEixos = eixoX ? [svg("text", { x: L - margem - 12, y: oy - 8 }, eixoX), svg("text", { x: ox + 18, y: margem + 12 }, eixoY)] : [];
  if (eixoX) ocupados.push([L - margem - 24, oy - 21, L - margem, oy - 5], [ox + 5, margem, ox + 31, margem + 15]);
  const naCurva = g.curvas.flatMap(({ trechos }) => trechos.flatMap((t) => t.slice(1).flatMap(([x, y], i) => {
    const [de, ate] = [[px(t[i][0]), py(t[i][1])], [px(x), py(y)]];
    const n = Math.max(1, Math.ceil(Math.hypot(ate[0] - de[0], ate[1] - de[1]) / 4));
    return Array.from({ length: n + 1 }, (_, k) => [de[0] + ((ate[0] - de[0]) * k) / n, de[1] + ((ate[1] - de[1]) * k) / n]);
  })));
  const cabe = (x, y, texto, tamanho = 8, longeDaCurva = false) => {
    const meia = (texto.length * tamanho) / 2 + 3;
    const caixa = [x - meia, y - 13, x + meia, y + 3];
    if (caixa[0] < 0 || caixa[2] > L || caixa[1] < 0 || caixa[3] > A) return false;
    if (ocupados.some((o) => caixa[0] < o[2] && caixa[2] > o[0] && caixa[1] < o[3] && caixa[3] > o[1])) return false;
    if (longeDaCurva && naCurva.some(([cx, cy]) => cx > caixa[0] && cx < caixa[2] && cy > caixa[1] && cy < caixa[3])) return false;
    ocupados.push(caixa);
    return true;
  };

  const nomes = [];
  const sinais = g.pontos.map((p) => {
    const [x, y] = [px(p.x), py(p.y)];
    const lugares = [[-16, -12], [16, -12], [16, 24], [-16, 24], [0, -16], [0, 28], [22, -6], [-22, -6], [22, 18], [-22, 18]];
    const [dx, dy] = lugares.find(([a, b]) => cabe(x + a, y + b, p.nome, 9, true)) ?? lugares.find(([a, b]) => cabe(x + a, y + b, p.nome, 9)) ?? lugares[0];
    nomes.push(svg("text", { x: x + dx, y: y + dy, class: "nome" }, p.nome));
    return svg("circle", { cx: x, cy: y, r: 5.5, class: p.vazado ? "ponto vazado" : "ponto" });
  });

  const numeros = [];
  const grade = [];
  g.marcasX.forEach((x, i) => {
    grade.push(svg("path", { d: `M${px(x)} ${margem}V${A - margem}` }));
    const texto = g.rotulosX?.[i] ?? rotular(x);
    const y = oy + 18 > A ? oy - 8 : oy + 18;
    if (x !== 0 && cabe(px(x), y, texto)) numeros.push(svg("text", { x: px(x), y }, texto));
  });
  for (const y of g.marcasY) {
    grade.push(svg("path", { d: `M${margem} ${py(y)}H${L - margem}` }));
    const texto = rotular(y);
    const recuo = (texto.length * 8) / 2 + 8;
    const x = ox - recuo < 4 + recuo - 8 ? ox + recuo : ox - recuo;
    if (y !== 0 && cabe(x, py(y) + 5, texto)) numeros.push(svg("text", { x, y: py(y) + 5 }, texto));
  }

  const recorte = `recorte-${++contador}`;
  const caminho = (trechos) => trechos.map((t) => `M${t.map(([x, y]) => `${px(x).toFixed(2)} ${py(y).toFixed(2)}`).join("L")}`).join("");
  const eixos = [dentro(0, g.y) && `M${margem} ${oy}H${L - margem}`, dentro(0, g.x) && `M${ox} ${margem}V${A - margem}`].filter(Boolean).join("");
  const lista = new Intl.ListFormat("pt-BR");
  const legenda = [
    ...(g.curvas.length > 1 ? [criar("p", "", ...g.curvas.map(({ nome }, i) => criar("span", "item", amostra(TRACOS[i]), ` ${nome} `)))] : []),
    ...(g.pontos.length ? [criar("p", "", ...g.pontos.flatMap((p, i) => [i ? "; " : "", criar("strong", "", p.nome), ` (${curto(p.x)}; ${curto(p.y)}): ${lista.format(p.papeis)}`]))] : []),
    ...(g.notas.length ? [criar("p", "", g.notas.join(" "))] : []),
  ];
  const imagem = quadro(L, A, `Gráfico de ${lista.format(g.curvas.map((c) => c.nome))}. ${legenda.map((l) => l.textContent.trim()).join(" ")}`,
    svg("defs", {}, svg("clipPath", { id: recorte }, svg("rect", { x: margem, y: margem, width: L - 2 * margem, height: A - 2 * margem }))),
    svg("g", { class: "malha" }, ...grade),
    svg("path", { d: eixos, class: "eixo" }),
    ...g.verticais.map(({ em }) => svg("path", { d: `M${px(em)} ${margem}V${A - margem}`, class: "traco escondido" })),
    ...g.horizontais.map(({ em }) => svg("path", { d: `M${margem} ${py(em)}H${L - margem}`, class: "traco escondido" })),
    ...g.auxiliares.map((s) => svg("path", { d: caminho([s]), class: "traco escondido" })),
    ...(g.solucao ?? []).map(([a, b]) => svg("path", { d: `M${px(a)} ${oy}H${px(b)}`, class: "solucao" })),
    svg("g", { "clip-path": `url(#${recorte})` }, ...g.curvas.map(({ trechos }, i) => svg("path", { d: caminho(trechos), class: TRACOS[i] })).reverse()),
    svg("g", { class: "numeros" }, ...numeros, ...nomesDosEixos),
    ...(g.textos ?? []).map(({ x, y, texto }) => svg("text", { x: px(x), y: py(y) + 5 }, texto)), ...sinais, ...nomes);
  return criar("figure", "grafico", imagem, criar("figcaption", "", ...legenda));
}

/* ---------- ciclo trigonométrico ---------- */

function desenharCiclo(_, { seno, cosseno, principal }) {
  const [L, A, R] = telaEstreita() ? [360, 320, 105] : [600, 380, 135];
  const [cx, cy] = [L / 2, A / 2];
  const [x, y] = [cx + R * cosseno, cy - R * seno];
  const r = R * 0.2;
  const angulo = (principal * Math.PI) / 180;
  // O valor do ângulo fica perto do começo do arco, no lado em que não estão os nomes "sen" e "cos" de cada quadrante.
  const meio = principal <= 90 ? Math.min(angulo / 2, Math.PI / 9) : principal <= 180 ? -Math.PI / 7 : principal <= 270 ? Math.PI / 9 : Math.PI / 3;
  const longe = r * 1.9 + 8;
  const [direita, acima] = [cosseno >= 0 ? 1 : -1, seno >= 0 ? 1 : -1];
  const partes = [
    svg("circle", { cx, cy, r: R, class: "contorno" }),
    svg("path", { d: `M${cx - R - 24} ${cy}H${cx + R + 24}M${cx} ${cy - R - 24}V${cy + R + 24}`, class: "eixo" }),
    svg("path", { d: `M${x} ${y}V${cy}M${x} ${y}H${cx}`, class: "traco escondido" }),
    // As partes grossas dos eixos são o cosseno (deitado) e o seno (em pé).
    svg("path", { d: `M${cx} ${cy}H${x}M${cx} ${cy}V${y}`, class: "solucao" }),
    svg("path", { d: `M${cx} ${cy}L${x} ${y}`, class: "traco" }),
    ...(principal ? [svg("path", { d: `M${cx + r} ${cy}A${r} ${r} 0 ${principal > 180 ? 1 : 0} 0 ${cx + r * Math.cos(angulo)} ${cy - r * Math.sin(angulo)}`, class: "traco" }),
      svg("text", { x: cx + longe * Math.cos(meio), y: cy - longe * Math.sin(meio) + 5 }, `${curto(principal)}°`)] : []),
    svg("circle", { cx: x, cy: y, r: 5.5, class: "ponto" }),
    svg("text", { x: x + direita * 16, y: y - acima * 12 + (acima < 0 ? 10 : 0), class: "nome" }, "P"),
  ];
  if (Math.abs(cosseno) > 0.15) partes.push(svg("text", { x: (cx + x) / 2, y: cy + (acima > 0 ? 22 : -12) }, "cos"));
  if (Math.abs(seno) > 0.15) partes.push(svg("text", { x: cx - direita * 22, y: (cy + y) / 2 + 5 }, "sen"));
  return criar("figure", "grafico", quadro(L, A, `Ciclo trigonométrico com o ângulo de ${curto(principal)}°. Cosseno ${curto(cosseno)} e seno ${curto(seno)}.`, ...partes),
    criar("figcaption", "", criar("strong", "", "P"), ` (${curto(cosseno)}; ${curto(seno)}): o cosseno é a distância na horizontal, e o seno, na vertical.`));
}

/* ---------- estatística ---------- */

function desenharLinhas(_, { linhas, media }) {
  const [L, A] = telaEstreita() ? [360, 270] : [600, 340];
  const [esquerda, direita, cima, baixo] = [40, 12, 34, 34];
  const g = graficoDeLinhas(linhas, media);
  const px = (x) => esquerda + ((x - g.x[0]) / (g.x[1] - g.x[0])) * (L - esquerda - direita);
  const py = (y) => A - baixo - (y / g.y[1]) * (A - cima - baixo);

  let ocupado = -Infinity;
  const nomes = g.pontos.flatMap(({ x, nome }) => {
    // Os nomes que se encostariam não são escritos.
    const meia = (nome.length * 8) / 2 + 3;
    if (px(x) - meia < ocupado) return [];
    ocupado = px(x) + meia;
    return [svg("text", { x: px(x), y: A - baixo + 20 }, nome)];
  });
  const partes = [
    svg("g", { class: "malha" }, ...g.marcas.map((m) => svg("path", { d: `M${esquerda} ${py(m)}H${L - direita}` }))),
    svg("path", { d: `M${esquerda} ${py(0)}H${L - direita}M${esquerda} ${cima}V${py(0)}`, class: "eixo" }),
    svg("g", { class: "numeros" }, ...g.marcas.map((m) => svg("text", { x: esquerda - 8, y: py(m) + 5, style: "text-anchor: end" }, curto(m))), ...nomes),
    svg("text", { x: 6, y: 20, style: "text-anchor: start" }, "f"),
  ];
  const legenda = ["Cada ponto mostra quantas vezes o valor aparece, ou o peso dele."];
  if (g.media !== undefined) {
    const x = px(g.media);
    const nome = `média ${curto(media)}`;
    const meia = nome.length * 4 + 6;
    partes.push(svg("path", { d: `M${x} ${cima - 6}V${py(0)}`, class: "traco escondido media" }),
      svg("text", { x: Math.min(Math.max(x, esquerda + meia), L - meia), y: 20, class: "nome-media" }, nome));
    legenda.push("A linha tracejada é a média.");
  } else legenda.push("Os espaços entre os pontos não seguem a escala, porque há valores muito distantes.");
  // A linha e os pontos ficam por cima da média.
  partes.push(svg("path", { d: `M${g.pontos.map(({ x, altura }) => `${px(x)} ${py(altura)}`).join("L")}`, class: "traco" }),
    ...g.pontos.map(({ x, altura }) => svg("circle", { cx: px(x), cy: py(altura), r: g.pontos.length > 30 ? 2.5 : 4.5, class: "ponto-linha" })));
  const descricao = linhas.slice(0, 20).map(([v, f]) => `${curto(v)}: ${curto(f)}`).join("; ");
  return criar("figure", "grafico", quadro(L, A, `Gráfico de linhas. ${descricao}. Média ${curto(media)}.`, ...partes),
    criar("figcaption", "", legenda.join(" ")));
}

/* ---------- conjuntos ---------- */

// valores.diagrama: { conjuntos: ["A", "B"], regioes: { A: [1, 2], AB: [3] } }.
function desenharConjuntos(_, { diagrama: dados }) {
  const nomes = dados.conjuntos;
  const desenho = diagrama(nomes.length);
  if (!desenho) return criar("figure", "grafico", criar("figcaption", "", "O diagrama é desenhado com até 4 conjuntos."));
  const { tamanho: [L, A], formas, lugares } = desenho;
  const id = `conjuntos-${++contador}`;
  const forma = (nome, extra = {}) => {
    const { x, y, rx, ry, giro } = formas[nome];
    return svg("ellipse", { cx: x, cy: y, rx, ry, transform: giro ? `rotate(${giro} ${x} ${y})` : undefined, ...extra });
  };
  const defs = nomes.flatMap((nome) => [
    svg("clipPath", { id: `${id}-dentro-${nome}` }, forma(nome)),
    svg("mask", { id: `${id}-fora-${nome}`, maskUnits: "userSpaceOnUse", x: 0, y: 0, width: L, height: A },
      svg("rect", { width: L, height: A, fill: "white" }), forma(nome, { fill: "black" })),
  ]);
  // Cada camada recorta a de dentro: clipPath fica com o que é do conjunto, e mask, com o que não é.
  const pintar = (dentro, fora = []) => {
    let camada = forma(dentro[0]);
    for (const nome of dentro.slice(1)) camada = svg("g", { "clip-path": `url(#${id}-dentro-${nome})` }, camada);
    for (const nome of fora) camada = svg("g", { mask: `url(#${id}-fora-${nome})` }, camada);
    return camada;
  };

  const menos = (nome) => nomes.filter((n) => n !== nome);
  // Cada operação: nome, explicação, desenho e quais regiões fazem parte dela.
  const operacoes = [[nomes.join(" ∪ "), "tudo o que está em pelo menos um", () => nomes.map((n) => forma(n)), () => true],
    [nomes.join(" ∩ "), nomes.length === 2 ? "só o que está nos dois ao mesmo tempo" : "só o que está em todos ao mesmo tempo", () => [pintar(nomes)], (regiao) => regiao.length === nomes.length]];
  if (nomes.length === 3) {
    for (const n of [...nomes].reverse()) operacoes.push([menos(n).join(" ∩ "), `o que está em ${menos(n).join(" e ")}, mesmo que também esteja em ${n}`, () => [pintar(menos(n))], (regiao) => menos(n).every((m) => regiao.includes(m))]);
  }
  for (const n of nomes) {
    operacoes.push(nomes.length === 2
      ? [`${n} - ${menos(n)[0]}`, `o que está em ${n} e não está em ${menos(n)[0]}`, () => [pintar([n], menos(n))], (regiao) => regiao === n]
      : [`Só ${n}`, `o que está em ${n} e em nenhum outro`, () => [pintar([n], menos(n))], (regiao) => regiao === n]);
  }

  // O quadro é fixo, por causa das formas: no celular, são as letras que crescem.
  const letra = telaEstreita() ? 21 : 16;
  const textos = Object.entries(lugares).flatMap(([regiao, { x, y, largura, linhas: maximo }]) => {
    const linhas = distribuir((dados.regioes[regiao] ?? []).map(rotular), largura, Math.max(1, telaEstreita() ? Math.floor(maximo * 0.75) : maximo), letra * 0.58);
    return linhas.map((texto, i) => svg("text", { x, y: y + 6 + (i - (linhas.length - 1) / 2) * letra * 1.4, style: `font-size: ${letra}px` }, texto));
  });

  const pintura = svg("g", { class: "pintura" });
  const descricao = Object.entries(dados.regioes).map(([regiao, itens]) => `só em ${[...regiao].join(" e ")}: ${itens.map(rotular).join(", ") || "vazio"}`).join("; ");
  const imagem = quadro(L, A, `Diagrama de Venn. ${descricao}.`, svg("defs", {}, ...defs), pintura,
    ...nomes.map((n) => forma(n, { class: "contorno" })),
    ...nomes.map((n) => svg("text", { x: desenho.nomes[n][0], y: desenho.nomes[n][1], class: "conjunto" }, n)), ...textos);

  const legenda = criar("figcaption", "", "Escolha uma operação para pintar a região.");
  legenda.setAttribute("aria-live", "polite");
  const botoes = operacoes.map(([nome, explicacao, desenhar, faz]) => {
    const elementos = Object.entries(dados.regioes).filter(([regiao]) => faz(regiao)).flatMap(([, itens]) => itens).sort((a, b) => a - b);
    const botao = criar("button", "", nome);
    botao.type = "button";
    botao.setAttribute("aria-pressed", "false");
    botao.addEventListener("click", () => {
      botoes.forEach((b) => b.setAttribute("aria-pressed", String(b === botao)));
      pintura.replaceChildren(...desenhar());
      legenda.replaceChildren(criar("strong", "", `${nome} = ${escreverConjunto(elementos)}`), criar("br"), explicacao);
    });
    return botao;
  });
  return criar("figure", "grafico", imagem, criar("div", "botoes", ...botoes), legenda);
}

/* ---------- figuras ---------- */

function desenharFigura(corpo) {
  const desenho = figura(corpo.figura, corpo);
  if (!desenho) return undefined;
  const [L, A, margemY] = telaEstreita() ? [340, 270, 34] : [480, 320, 38];
  // Os textos ao lado da figura precisam caber na margem.
  const aoLado = desenho.partes.filter((p) => ["direita", "esquerda", "diagonal", "esquerda_do_vertice"].includes(p.lado)).map((p) => p.texto.length * 8 + 16);
  const margemX = Math.min(190, Math.max(50, ...aoLado));
  const { x, y } = limites(desenho.partes);
  // A mesma escala na largura e na altura mantém a forma.
  const escala = Math.min((L - 2 * margemX) / (x[1] - x[0]), (A - 2 * margemY) / (y[1] - y[0]));
  const px = (v) => L / 2 + (v - (x[0] + x[1]) / 2) * escala;
  const py = (v) => A / 2 - (v - (y[0] + y[1]) / 2) * escala;
  const afastar = { baixo: [0, 22, "middle"], cima: [0, -9, "middle"], direita: [10, 5, "start"], diagonal: [12, 18, "start"], dentro_direita: [8, 2, "start"], dentro_esquerda: [-8, 0, "end"], inclinado: [-10, -3, "end"], inclinado_direita: [10, -3, "start"], esquerda_do_vertice: [-10, 5, "end"], esquerda: [-10, 5, "end"], centro: [0, 5, "middle"] };

  const partes = desenho.partes.map((p) => {
    const classe = p.tracejada ? "traco escondido" : "traco";
    if (p.tipo === "poligono") return svg("polygon", { points: p.pontos.map(([a, b]) => `${px(a)},${py(b)}`).join(" "), class: p.classe ?? (desenho.plana ? "traco cheio" : "traco") });
    if (p.tipo === "linha") return svg("path", { d: `M${p.pontos.map(([a, b]) => `${px(a)} ${py(b)}`).join("L")}`, class: p.pontos.length > 2 ? "traco sem-fundo" : classe });
    if (p.tipo === "setor") {
      const [cx, cy, r] = [px(p.x), py(p.y), p.r * escala];
      const volta = p.angulo >= 360;
      // Um arco de volta inteira começaria e terminaria no mesmo ponto, e o SVG não o desenharia.
      const graus = volta ? 359.99 : p.angulo;
      const em = (g) => `${cx + r * Math.cos((g * Math.PI) / 180)} ${cy - r * Math.sin((g * Math.PI) / 180)}`;
      const inicio = p.inicio ?? 0;
      const fim = em(inicio + graus);
      const arco = `${em(inicio)}A${r} ${r} 0 ${graus > 180 ? 1 : 0} 0 ${fim}`;
      return svg("path", p.marca ? { d: `M${arco}`, class: "traco" } : { d: `M${cx} ${cy}L${arco}Z`, class: "traco fatia" });
    }
    if (p.tipo === "ponto") return svg("circle", { cx: px(p.x), cy: py(p.y), r: 3.5, class: "ponto" });
    if (p.tipo === "texto") {
      const [dx, dy, ancora] = afastar[p.lado];
      // O texto nunca passa da borda do quadro.
      const largura = p.texto.length * 8 + 4;
      const x = ancora === "end" ? Math.max(px(p.x) + dx, largura) : ancora === "start" ? Math.min(px(p.x) + dx, L - largura) : px(p.x) + dx;
      return svg("text", { x, y: py(p.y) + dy, style: `text-anchor: ${ancora}` }, p.texto);
    }
    const [rx, ry] = [p.rx * escala, p.ry * escala];
    if (p.parte === "toda") return svg("ellipse", { cx: px(p.x), cy: py(p.y), rx, ry, class: desenho.plana ? "traco cheio" : "traco" });
    return svg("path", { d: `M${px(p.x) - rx} ${py(p.y)}A${rx} ${ry} 0 0 ${p.parte === "frente" ? 0 : 1} ${px(p.x) + rx} ${py(p.y)}`, class: classe });
  });
  // Os textos ficam por cima das linhas.
  partes.sort((a, b) => (a.tagName === "text") - (b.tagName === "text"));
  const medidas = desenho.partes.filter((p) => p.tipo === "texto").map((p) => p.texto).join(", ");
  const imagem = quadro(L, A, `Desenho da figura${medidas ? `, com ${medidas}` : ""}.`, ...partes);
  const avisos = [desenho.legenda ?? [], desenho.foraDeEscala && "Desenho fora de escala: as medidas são muito diferentes entre si"].flat().filter(Boolean);
  return criar("figure", "grafico", imagem, ...(avisos.length ? [criar("figcaption", "", ...avisos.map((aviso) => criar("p", "", ...montarFormula(`${aviso}.`))))] : []));
}

// Na lei dos senos, os mesmos dados podem formar dois triângulos.
function desenharSolucoes(solucoes) {
  const figuras = solucoes.map((s) => desenharFigura({ ...s, figura: "triangulo_qualquer" }));
  if (figuras.length === 1) return figuras[0];
  return criar("div", "", ...figuras.flatMap((f, i) => [criar("h3", "", `${i + 1}ª solução`), f]));
}

// Desenhos com as letras da fórmula, mostrados antes da conta: [figura, legenda].
const GENERICOS = {
  "triangulo-retangulo": (modo) => ["triangulo_retangulo", {
    hipotenusa: "A hipotenusa h fica em frente ao ângulo reto. a e b são os catetos.",
    metricas: "A altura vai até a hipotenusa h e a divide em m, do lado de a, e n, do lado de b.",
  }[modo] ?? "O cateto a fica em frente ao ângulo θ, e o b, ao lado dele."],
  "lei-dos-cossenos": () => ["triangulo_qualquer", "O ângulo C fica entre os lados a e b, em frente ao lado c."],
  "lei-dos-senos": () => ["triangulo_qualquer", "Cada ângulo fica em frente ao lado de mesma letra."],
};

// O esquema da divisão na chave, só como ilustração: os números são digitados nos campos abaixo.
function desenharChave() {
  const letra = (x, y, texto) => svg("text", { x, y, class: "letra-da-chave" }, texto);
  const figura = criar("figure", "grafico generico", quadro(300, 130, "Esquema da chave: dividendo D(x) à esquerda, divisor d(x) à direita, resto R(x) embaixo do dividendo e quociente Q(x) embaixo do divisor.",
    svg("path", { d: "M150 14V66H270", class: "traco chave" }), letra(90, 48, "D(x)"), letra(210, 48, "d(x)"), letra(90, 104, "R(x)"), letra(210, 104, "Q(x)")),
  criar("figcaption", "", "D(x) é o dividendo; d(x), o divisor; Q(x), o quociente; R(x), o resto."));
  return figura;
}

// modo: a opção escolhida, quando o desenho depende dela.
export function desenharGenerico(rota, modo) {
  if (rota === "divisao-de-polinomios") return desenharChave();
  if (!GENERICOS[rota]) return undefined;
  const [nome, legenda] = GENERICOS[rota](modo);
  const desenho = desenharFigura({ figura: nome, modo });
  desenho.classList.add("generico");
  desenho.append(criar("figcaption", "", legenda));
  return desenho;
}

// Os valores aparecem só nas letras da fórmula usada; as outras continuam como letras.
const LETRAS_DO_MODO = { hipotenusa: ["a", "b", "h"], seno: ["a", "h", "angulo"], cosseno: ["b", "h", "angulo"], tangente: ["a", "b", "angulo"], metricas: ["a", "b", "h", "altura", "m", "n"] };
function desenharRetangulo({ modo }, valores) {
  const usados = Object.fromEntries(LETRAS_DO_MODO[modo].map((letra) => [letra, valores[letra]]));
  return desenharFigura({ ...usados, modo, real: valores.m / valores.h, figura: "triangulo_retangulo" });
}

const GRAFICOS = {
  estatistica: desenharLinhas,
  "segundo-grau": desenharParabola,
  "ciclo-trigonometrico": desenharCiclo,
  ...Object.fromEntries(ROTAS_DE_FUNCOES.map((rota) => [rota, (corpo, valores) => desenharFuncao(rota, corpo, valores)])),
  conjuntos: desenharConjuntos,
  "geometria-plana": desenharFigura,
  "geometria-espacial": desenharFigura,
  "teorema-de-tales": (_, valores) => desenharFigura({ ...valores, figura: "tales" }),
  "triangulo-retangulo": desenharRetangulo,
  "lei-dos-cossenos": (_, valores) => desenharFigura({ ...valores, figura: "triangulo_qualquer" }),
  "lei-dos-senos": (_, valores) => desenharSolucoes([valores, valores.segunda_solucao].filter(Boolean)),
  "setor-circular": (corpo) => desenharFigura({ ...corpo, figura: "setor" }),
};

// corpo: o que o aluno digitou; valores: a resposta da API. Devolve undefined se o cálculo não tiver gráfico.
export function desenharGrafico(rota, corpo, valores) {
  try {
    return GRAFICOS[rota]?.(corpo, valores);
  } catch (erro) {
    // Sem o desenho, a resposta continua útil.
    console.error(erro);
    return undefined;
  }
}
