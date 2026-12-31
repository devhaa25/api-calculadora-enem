// Gráficos e desenhos de Química.
//
// Código de cores (classes cor-1 a cor-5, de estilo.css). Todo elemento colorido também tem rótulo, traço ou forma próprios.
//   reações     reagentes = azul (1); produtos = laranja (2); caminho com catalisador = verde (3)
//   cargas      elétrons, partículas beta e ânions = azul (1); prótons, núcleo e cátions = vermelho (5); nêutrons sem cor
//   pilha       ânodo = laranja (2); cátodo = verde (3); elétrons = azul (1), como no átomo.
//               O ânodo da pilha é o polo negativo: em vermelho, pareceria carga positiva.
//   soluções    líquido e o que está dissolvido = azul (1); soluto em grãos ou no fundo = laranja (2); mistura = verde (3)
//   pH          ácido = vermelho (5); básico = azul (1); o neutro quase não tem cor
//   orgânica    ligações que definem o tipo do composto = laranja (2); o resto da cadeia sem cor
//   barras      itens comparados = azul (1); o mais comum = laranja (2); o reagente que acaba primeiro = vermelho (5).
//               Combustíveis: a mesma cor para o mesmo combustível nos dois gráficos
//   eixos       as curvas recebem 1 e 2, na ordem, de graficos.js; os pontos ficam na cor do texto, para se destacarem
// Setas de medida (ΔH, Ea), eixos e recipientes ficam na cor do texto.
import { curto } from "./desenhos.js";
import { janela, montar, ponto, tracar } from "./plano.js";
import { barras, criar, quadro, svg, telaEstreita } from "./svg.js";

const encurtar = (nome, maximo = 13) => (nome.length > maximo ? `${nome.slice(0, maximo - 1)}…` : nome);
const comSinal = (x) => (x > 0 ? `+${curto(x)}` : curto(x));
const INDICES = "₀₁₂₃₄₅₆₇₈₉";
const indice = (n) => String(n).replace(/\d/g, (d) => INDICES[d]);

/* ---------- peças dos desenhos ---------- */

const escrever = (x, y, texto, { classe, ancora } = {}) => svg("text", { x, y, class: classe, style: ancora && `text-anchor: ${ancora}` }, texto);
const linha = (d, classe = "traco") => svg("path", { d, class: classe });
const figura = (largura, altura, descricao, partes, legenda) =>
  criar("figure", "grafico", quadro(largura, altura, `${descricao}. ${legenda}`, ...partes), criar("figcaption", "", legenda));

function seta(x1, y1, x2, y2, classe = "traco") {
  const angulo = Math.atan2(y2 - y1, x2 - x1);
  const lado = (giro) => `${x2 - 9 * Math.cos(angulo + giro)} ${y2 - 9 * Math.sin(angulo + giro)}`;
  return linha(`M${x1} ${y1}L${x2} ${y2}M${lado(0.45)}L${x2} ${y2}L${lado(-0.45)}`, classe);
}

const bequer = (x, y, largura, altura) => linha(`M${x} ${y}V${y + altura}H${x + largura}V${y}`);

/* ---------- átomo ---------- */

const NUCLEO = 24;

// Lugares dos elétrons em cada camada. O topo fica livre, para o nome da camada.
export function camadasDoAtomo(camadas, raio) {
  const lista = Object.entries(camadas);
  const passo = Math.min(48, (raio - NUCLEO) / lista.length);
  return lista.map(([letra, quantos], i) => {
    const r = NUCLEO + passo * (i + 1);
    const livre = Math.min(0.9, 24 / r);
    const eletrons = Array.from({ length: quantos }, (_, k) => {
      const angulo = -Math.PI / 2 + livre + ((k + 0.5) / quantos) * 2 * (Math.PI - livre);
      return [r * Math.cos(angulo), r * Math.sin(angulo)];
    });
    return { letra, quantos, r, eletrons };
  });
}

function desenharCamadas(_, { simbolo, camadas }) {
  if (!Object.keys(camadas).length) return undefined;
  const [L, A] = telaEstreita() ? [360, 340] : [600, 380];
  const [cx, cy] = [L / 2, A / 2 + 4];
  const lista = camadasDoAtomo(camadas, A / 2 - 20);
  const ultima = lista.at(-1);
  const partes = [
    ...lista.map(({ r }) => svg("circle", { cx, cy, r, class: r === ultima.r ? "contorno orbita externa cor-1" : "contorno orbita" })),
    svg("circle", { cx, cy, r: NUCLEO - 6, class: "traco fatia cor-5" }),
    escrever(cx, cy + 6, simbolo, { classe: "nome" }),
    ...lista.flatMap(({ eletrons }) => eletrons.map(([x, y]) => svg("circle", { cx: cx + x, cy: cy + y, r: 3.8, class: "ponto-linha cor-1" }))),
    ...lista.map((c) => escrever(cx, cy - c.r + 5, `${c.letra} ${c.quantos}`, { classe: c === ultima ? "camada externa" : "camada" })),
  ];
  return figura(L, A, `Camadas do átomo: ${lista.map((c) => `${c.letra} com ${c.quantos}`).join(", ")}`, partes,
    `Cada ponto azul é um elétron. A camada mais externa, de traço grosso, é a ${ultima.letra}, com ${ultima.quantos}. Desenho fora de escala.`);
}

function desenharParticulas(_, { z, neutrons, eletrons }) {
  const [L, A] = telaEstreita() ? [360, 270] : [600, 290];
  const [cx, cy, R] = [L / 2, A / 2 + 6, A / 2 - 24];
  return figura(L, A, "Átomo com o núcleo no centro e a eletrosfera em volta", [
    svg("circle", { cx, cy, r: R, class: "traco escondido cor-1" }),
    // Metade do núcleo para os prótons e metade para os nêutrons, com espaço para os números.
    linha(`M${cx - 50} ${cy}A50 50 0 0 1 ${cx + 50} ${cy}Z`, "traco fatia cor-5"),
    linha(`M${cx - 50} ${cy}A50 50 0 0 0 ${cx + 50} ${cy}Z`, "traco cheio"),
    escrever(cx, cy - 14, `${z} p⁺`),
    escrever(cx, cy + 25, `${neutrons} n⁰`),
    escrever(cx, cy - R + 5, `${eletrons} e⁻`, { classe: "nome" }),
    escrever(cx, cy + R - 14, "eletrosfera", { classe: "camada" }),
    escrever(cx, cy + 68, "núcleo", { classe: "camada" }),
  ], "Os prótons (p⁺, em vermelho) e os nêutrons (n⁰, sem cor) ficam no núcleo; os elétrons (e⁻), na região azul em volta. Desenho fora de escala: o núcleo é muito menor.");
}

// As setas ligam os subníveis de mesma soma n + l, na ordem de energia.
const SUBNIVEIS = [1, 2, 3, 4, 4, 3, 2]; // quantos subníveis o diagrama traz em cada nível
function diagramaDePauling() {
  const px = (l) => 60 + l * 74;
  const py = (n) => 32 + (n - 1) * 42;
  const partes = [];
  for (let soma = 1; soma <= 8; soma++) {
    const naSeta = [0, 1, 2, 3].filter((l) => soma - l >= 1 && soma - l <= 7 && l < SUBNIVEIS[soma - l - 1]);
    const [fim, comeco] = [naSeta[0], naSeta.at(-1)];
    partes.push(seta(px(comeco) + 30, py(soma - comeco) - 17, px(fim) - 34, py(soma - fim) + 19, "traco cor-1"));
  }
  SUBNIVEIS.forEach((quantos, i) => {
    for (let l = 0; l < quantos; l++) partes.push(escrever(px(l), py(i + 1) + 5, `${i + 1}${"spdf"[l]}`, { classe: "nome" }));
  });
  const desenho = figura(340, 320, "Diagrama de Pauling", partes, "Siga as setas, de cima para baixo: 1s, 2s, 2p, 3s, 3p, 4s, 3d… Cabem 2 elétrons em s, 6 em p, 10 em d e 14 em f.");
  desenho.classList.add("generico");
  return desenho;
}

/* ---------- íons ---------- */

function desenharIons(_, { cation, anion, cations, anions, carga_cation, carga_anion }) {
  const [L, A, r] = [telaEstreita() ? 360 : 600, 100, 30];
  // Os íons se alternam: + - + - +.
  const ordem = [];
  for (let i = 0; i < Math.max(cations, anions); i++) {
    const par = [i < cations && cation, i < anions && anion];
    ordem.push(...(anions > cations ? par.reverse() : par).filter(Boolean));
  }
  const passo = 2 * r + 8;
  const inicio = L / 2 - ((ordem.length - 1) * passo) / 2;
  const partes = ordem.flatMap((ion, i) => [
    svg("circle", { cx: inicio + i * passo, cy: A / 2, r, class: `traco fatia ${ion === cation ? "cor-5" : "cor-1"}` }),
    escrever(inicio + i * passo, A / 2 + 5, ion),
  ]);
  return figura(L, A, `${cations} de ${cation} e ${anions} de ${anion}`, partes,
    `${cations}·(+${carga_cation}) + ${anions}·(−${carga_anion}) = 0: as cargas do cátion (vermelho) e do ânion (azul) se anulam. A fórmula mostra a proporção entre os íons.`);
}

/* ---------- soluções ---------- */

function desenharSolubilidade({ agua, soluto }, { maximo, corpo_de_fundo: fundo, ainda_dissolve: cabe }) {
  const [L, A, largura] = [telaEstreita() ? 360 : 600, 230, 240];
  const [x, topo, base] = [(L - largura) / 2, 20, 210];
  const nivel = 60;
  const alturaDoFundo = fundo ? 38 : 0;
  const partes = [
    svg("rect", { x, y: nivel, width: largura, height: base - nivel - alturaDoFundo, class: "liquido cor-1" }),
    ...(fundo ? [svg("rect", { x, y: base - alturaDoFundo, width: largura, height: alturaDoFundo, class: "barra cor-2" }), escrever(L / 2, base - 14, `${curto(fundo)} g no fundo`)] : []),
    bequer(x, topo, largura, base - topo),
    escrever(L / 2, 115, `${curto(Math.min(soluto, maximo))} g dissolvidos`, { classe: "nome" }),
    escrever(L / 2, 142, cabe ? `cabem mais ${curto(cabe)} g` : "é o máximo"),
  ];
  return figura(L, A, "Béquer com a solução", partes, `Em ${curto(agua)} g de água, cabem no máximo ${curto(maximo)} g de soluto. Desenho fora de escala.`);
}

// Alturas do líquido, na proporção dos volumes, até onde dá para ver.
export function alturasDaDiluicao(v1, v2, altura) {
  const razao = v1 / v2;
  return { antes: altura * Math.max(razao, 0.14), depois: altura, foraDeEscala: razao < 0.14 };
}

function desenharDiluicao(_, { c1, v1, c2, v2, solvente }) {
  const [L, A] = [telaEstreita() ? 360 : 600, 270];
  const [largura, base, cheio] = [130, 206, 140];
  const { antes, depois, foraDeEscala } = alturasDaDiluicao(v1, v2, cheio);
  const lado = (centro, altura, titulo, c, v, n) => [
    svg("rect", { x: centro - largura / 2, y: base - altura, width: largura, height: altura, class: "liquido cor-1" }),
    // Os mesmos 12 pontos de soluto nos dois lados.
    ...Array.from({ length: 12 }, (_, i) => svg("circle", {
      cx: centro - largura / 2 + ((i % 6) + 0.5 + (i > 5 ? 0.12 : -0.12)) * (largura / 6), cy: base - altura * (i > 5 ? 0.27 : 0.73), r: 3.2, class: "ponto-linha cor-2",
    })),
    bequer(centro - largura / 2, base - cheio - 16, largura, cheio + 16),
    escrever(centro, 26, titulo, { classe: "nome" }),
    escrever(centro, base + 24, `C${indice(n)} = ${curto(c)}`),
    escrever(centro, base + 46, `V${indice(n)} = ${curto(v)}`),
  ];
  const partes = [...lado(L * 0.25, antes, "antes", c1, v1, 1), ...lado(L * 0.75, depois, "depois", c2, v2, 2), seta(L / 2 - 16, 130, L / 2 + 16, 130)];
  return figura(L, A, "Dois béqueres, antes e depois da diluição", partes,
    `Os pontos laranja são o soluto: a quantidade é a mesma, espalhada em mais líquido. Solvente adicionado: ${curto(solvente)}.${foraDeEscala ? " Volumes fora de escala." : ""}`);
}

// Com duas soluções, cada uma tem a sua cor. Com mais, faltariam cores: todas ficam em azul.
const desenharMistura = ({ concentracoes }, { concentracao }) => barras(
  [...concentracoes.map((c, i) => ({ nome: `Solução ${i + 1}`, valor: c, texto: curto(c), cor: concentracoes.length === 2 ? i + 1 : 1 })), { nome: "Mistura", valor: concentracao, texto: curto(concentracao), cor: 3 }],
  "Concentrações das soluções e da mistura", "A concentração da mistura (em verde) fica entre a menor e a maior.");

/* ---------- partes de um todo ---------- */

function desenharIsotopos({ massas, abundancias }, { massa_atomica: media }) {
  const maior = Math.max(...abundancias);
  const comum = abundancias.filter((a) => a === maior).length === 1;
  return barras(massas.map((m, i) => ({ nome: `${curto(m)} u`, valor: abundancias[i], texto: `${curto(abundancias[i])}%`, cor: comum && abundancias[i] === maior ? 2 : 1 })),
    "Abundância dos isótopos", comum ? `O isótopo mais comum, em laranja, é o que mais puxa a média (${curto(media)} u).` : `Quanto mais comum o isótopo, mais ele puxa a média (${curto(media)} u).`);
}

const desenharGases = (_, { parciais, fracoes }) => barras(
  parciais.map((p, i) => ({ nome: `Gás ${i + 1}`, valor: p, texto: `${curto(p)} atm (${curto(100 * fracoes[i])}%)` })),
  "Pressões parciais", "Cada gás responde por uma parte da pressão, na mesma proporção dos mols.");

const desenharComposicao = (_, { porcentagens }) => barras(
  Object.entries(porcentagens).map(([elemento, p]) => ({ nome: elemento, valor: p, texto: `${curto(p)}%` })),
  "Composição percentual em massa", "Parte da massa que vem de cada elemento.");

// Com um só reagente informado, não há o que comparar.
function desenharLimitante(_, { proporcoes, limitante }) {
  const itens = Object.entries(proporcoes);
  if (itens.length < 2) return undefined;
  return barras(itens.map(([s, v]) => ({ nome: encurtar(s), valor: v, texto: `${curto(v)} mol`, cor: s === limitante ? 5 : 1 })), "Mols de cada reagente divididos pelo coeficiente",
    `Mols de cada reagente divididos pelo coeficiente dele. ${limitante ? "A menor barra, em vermelho, é a do reagente limitante: ele acaba primeiro." : "Barras praticamente iguais: nenhum reagente sobra."}`);
}

function desenharCombustiveis(_, { combustiveis }) {
  if (combustiveis.length < 2) return undefined;
  const comparar = (chave, unidade, descricao, legenda) =>
    barras(combustiveis.map((c, i) => ({ nome: encurtar(c.formula), valor: c[chave], texto: `${curto(c[chave])} ${unidade}`, cor: i + 1 })), descricao, legenda);
  return criar("div", "",
    comparar("energia_por_grama", "kJ/g", "Energia por grama", "Energia por grama: quanto maior, menos combustível é preciso levar."),
    comparar("co2_por_mj", "g", "CO₂ emitido para liberar 1000 kJ", "CO₂ emitido para liberar 1000 kJ: quanto menor, melhor para o clima."));
}

/* ---------- entalpia ---------- */

// Altura de cada patamar no quadro. niveis: entalpias, na ordem em que aparecem.
export function alturasDosNiveis(niveis, topo, base) {
  const [menor, maior] = [Math.min(...niveis), Math.max(...niveis)];
  return niveis.map((h) => (maior === menor ? (topo + base) / 2 : base - ((h - menor) / (maior - menor)) * (base - topo)));
}

// niveis: [{ nome, h, valor, cor }]; setas: o texto da variação entre cada patamar e o seguinte.
function diagramaDeEntalpia(niveis, setas, legenda) {
  const [L, A, margem] = telaEstreita() ? [360, 300, 34] : [600, 340, 44];
  const alturas = alturasDosNiveis(niveis.map((n) => n.h), 62, A - 46);
  const passo = (L - margem - 8) / niveis.length;
  const inicio = (i) => margem + i * passo;
  const partes = [seta(margem - 14, A - 14, margem - 14, 14), escrever(margem - 6, 24, "H (kJ)", { ancora: "start", classe: "camada" })];
  const textos = [];
  niveis.forEach(({ nome, valor, cor }, i) => {
    const y = alturas[i];
    const centro = inicio(i) + passo / 2;
    const [de, ate] = [inicio(i) + passo * 0.14, inicio(i) + passo * 0.86];
    partes.push(linha(`M${de} ${y}H${ate}`, cor ? `curva cor-${cor}` : "curva"));
    textos.push(escrever(centro, y - 9, nome));
    if (valor) textos.push(escrever(centro, y + 21, valor));
    if (i + 1 < niveis.length) {
      const [x, fim] = [inicio(i + 1), alturas[i + 1]];
      partes.push(linha(`M${ate} ${y}H${x}M${x} ${fim}H${x + passo * 0.14}`, "traco escondido"));
      if (Math.abs(fim - y) > 10) partes.push(seta(x, y, x, fim));
      if (setas[i] && Math.abs(fim - y) > 60) textos.push(escrever(x, (y + fim) / 2 + 5, setas[i], { classe: "variacao" }));
    }
  });
  return figura(L, A, "Diagrama de entalpia", [...partes, ...textos], legenda);
}

const sentido = (dh) => (dh < 0 ? "Os produtos ficam abaixo dos reagentes: a diferença é liberada como calor (exotérmica)."
  : dh > 0 ? "Os produtos ficam acima dos reagentes: a diferença é absorvida como calor (endotérmica)." : "Reagentes e produtos têm a mesma entalpia: não há troca de calor.");

const desenharTermoquimica = (_, { delta_h: dh, reagentes, produtos }) => diagramaDeEntalpia([
  { nome: "reagentes", h: reagentes, valor: `${curto(reagentes)} kJ`, cor: 1 }, { nome: "produtos", h: produtos, valor: `${curto(produtos)} kJ`, cor: 2 },
], [`ΔH = ${curto(dh)}`], sentido(dh));

const desenharLigacoes = (_, { delta_h: dh, rompidas, formadas }) => diagramaDeEntalpia([
  { nome: "reagentes", h: 0, cor: 1 }, { nome: "átomos", h: rompidas }, { nome: "produtos", h: dh, cor: 2 },
], [comSinal(rompidas), comSinal(-formadas)], `Romper as ligações: ${comSinal(rompidas)} kJ. Formar as novas: ${comSinal(-formadas)} kJ. ${sentido(dh)}`);

// Soma acumulada depois de cada equação, a partir de zero.
export const caminhoDeHess = (parcelas) => parcelas.reduce((lista, p) => [...lista, lista.at(-1) + p], [0]);

function desenharHess(_, { delta_h: dh, parcelas }) {
  if (parcelas.length < 2 || parcelas.length > (telaEstreita() ? 5 : 6)) return undefined;
  const niveis = caminhoDeHess(parcelas).map((h, i, { length }) => ({ h, ...(i === 0 ? { nome: "início", cor: 1 } : i === length - 1 ? { nome: "fim", cor: 2 } : { nome: `${i}ª` }) }));
  return diagramaDeEntalpia(niveis, [], `Cada seta é uma equação já ajustada: ${parcelas.map((p, i) => `${i + 1}ª, ${comSinal(p)} kJ`).join("; ")}. Do início ao fim, ΔH = ${curto(dh)} kJ.`);
}

/* ---------- energia de ativação ---------- */

function curvaDeEnergia({ er, ec, ep, ecat }, nomes, legenda, generico) {
  const [L, A] = generico || telaEstreita() ? [360, 300] : [600, 360];
  const energias = [er, ep, ec, ...(ecat === undefined ? [] : [ecat])];
  const [yr, yp, yc, ycat] = alturasDosNiveis(energias, 58, A - 74);
  const [x0, x1, xc, x2, x3] = [34, L * 0.3, L * 0.5, L * 0.7, L - 12];
  const curva = (topo, classe) => {
    const d = (xc - x1) * 0.55;
    return linha(`M${x0} ${yr}H${x1}C${x1 + d} ${yr} ${xc - d} ${topo} ${xc} ${topo}C${xc + d} ${topo} ${x2 - d} ${yp} ${x2} ${yp}H${x3}`, classe);
  };
  const partes = [
    linha(`M20 14V${A - 22}H${L - 8}`, "eixo"),
    linha(`M${x1} ${yr}H${x3}`, "traco escondido"),
    ...(ecat === undefined ? [] : [curva(ycat, "curva segunda cor-3")]),
    curva(yc, "curva"),
    linha(`M${x0} ${yr}H${x1}`, "curva cor-1"), linha(`M${x2} ${yp}H${x3}`, "curva cor-2"),
  ];
  const textos = [
    escrever(28, 24, "energia", { ancora: "start", classe: "camada" }),
    escrever(L - 10, A - 6, "caminho da reação", { ancora: "end", classe: "camada" }),
    escrever((x0 + x1) / 2, yr + 20, "reagentes"), escrever((x0 + x1) / 2, yr + 39, nomes.er),
    escrever(L * 0.78, yp + 20, "produtos"), escrever(L * 0.78, yp + 39, nomes.ep),
    escrever(xc, yc - 12, nomes.ec),
  ];
  const medir = (x, y, nome, ancora, classe) => {
    if (Math.abs(y - yr) < 16) return;
    partes.push(seta(x, yr, x, y, classe));
    if (Math.abs(y - yr) > 34) textos.push(escrever(x + (ancora === "end" ? -5 : 5), yr + (y - yr) * 0.2, nome, { ancora }));
  };
  if (ecat === undefined) medir(xc, yc, "Ea", "start");
  else {
    medir(xc + 6, yc + 1, "Ea", "start");
    medir(xc - 6, ycat + 1, "Ea'", "end", "traco cor-3");
  }
  if (Math.abs(yp - yr) >= 16) {
    partes.push(seta(L - 26, yr, L - 26, yp));
    if (Math.abs(yp - yr) > 34) textos.push(escrever(L - 26, (yr + yp) / 2 + 5, "ΔH"));
  }
  const desenho = figura(L, A, "Energia ao longo da reação", [...partes, ...textos], legenda);
  if (generico) desenho.classList.add("generico");
  return desenho;
}

function desenharAtivacao({ reagentes: er, complexo: ec, produtos: ep, com_catalisador: ecat }, { ea, dh, ea_catalisada: nova }) {
  const kj = (v) => `${curto(v)} kJ`;
  return curvaDeEnergia({ er, ec, ep, ecat: ecat ?? undefined }, { er: kj(er), ec: kj(ec), ep: kj(ep) },
    `Ea = ${kj(ea)}: a subida até o topo. ΔH = ${kj(dh)}: a diferença entre produtos e reagentes.${nova === undefined ? "" : ` Com catalisador (tracejada verde), a subida é menor: Ea' = ${kj(nova)}.`}`);
}

const ativacaoGenerica = () => curvaDeEnergia({ er: 50, ec: 120, ep: 20, ecat: 90 }, { er: "Er", ec: "Ec", ep: "Ep" },
  "Ec é o topo da curva cheia; Ecat, o da tracejada verde, com catalisador. Ea e Ea' são as subidas a partir de Er.", true);

/* ---------- pilha ---------- */

function desenharPilha(_, { ddp, anodo, catodo }) {
  const [L, A] = telaEstreita() ? [360, 320] : [600, 330];
  const [xa, xc, largura] = [L * 0.22, L * 0.78, L * 0.32];
  const [fio, borda, nivel, base] = [50, 150, 172, 240];
  const valor = `${curto(ddp)} V`;
  const meia = Math.max(28, valor.length * 4.5 + 6);
  const cela = (x, nome, polo, processo, cor) => [
    svg("rect", { x: x - largura / 2, y: nivel, width: largura, height: base - nivel, class: "liquido" }),
    bequer(x - largura / 2, borda, largura, base - borda),
    svg("rect", { x: x - 10, y: 92, width: 20, height: 132, class: `barra cor-${cor}` }),
    linha(`M${x} 92V${fio}`, "traco cor-1"),
    escrever(x, base + 22, encurtar(nome), { classe: "nome" }),
    escrever(x, base + 43, polo), escrever(x, base + 63, processo),
  ];
  const [ponteA, ponteC] = [xa + largura / 2 - 16, xc - largura / 2 + 16];
  const partes = [
    ...cela(xa, anodo, "ânodo (−)", "oxidação", 2), ...cela(xc, catodo, "cátodo (+)", "redução", 3),
    linha(`M${ponteA} 205V128H${ponteC}V205`, "ponte"),
    escrever(L / 2, 113, "ponte salina", { classe: "camada" }),
    // Os elétrons saem do ânodo, passam pelo fio e chegam ao cátodo.
    seta(xa, fio, L / 2 - meia, fio, "traco cor-1"), seta(L / 2 + meia, fio, xc, fio, "traco cor-1"),
    svg("rect", { x: L / 2 - meia, y: fio - 17, width: 2 * meia, height: 34, rx: 17, class: "traco cheio" }), escrever(L / 2, fio + 5, valor),
    escrever((xa + L / 2 - meia) / 2, fio - 12, "e⁻", { classe: "nome" }), escrever((xc + L / 2 + meia) / 2, fio - 12, "e⁻", { classe: "nome" }),
  ];
  return figura(L, A, `Pilha com ânodo de ${anodo} e cátodo de ${catodo}`, partes, `Os elétrons (e⁻, em azul) vão pelo fio, do ânodo (${encurtar(anodo)}) para o cátodo (${encurtar(catodo)}).`);
}

/* ---------- pH ---------- */

function escalaDePh(_, { ph }) {
  const [L, A, margem] = [telaEstreita() ? 360 : 600, 132, 18];
  const px = (v) => margem + (Math.min(14, Math.max(0, v)) / 14) * (L - 2 * margem);
  const nome = `pH ${curto(ph)}`;
  const meia = nome.length * 4.5 + 4;
  const x = px(ph);
  const partes = [
    ...Array.from({ length: 14 }, (_, i) => svg("rect", {
      x: px(i), y: 48, width: px(1) - px(0), height: 20, class: `faixa-de-ph ${i < 7 ? "cor-5" : "cor-1"}`, "fill-opacity": (Math.abs(i - 6.5) * 0.13).toFixed(2),
    })),
    svg("rect", { x: px(0), y: 48, width: px(14) - px(0), height: 20, class: "traco" }),
    svg("g", { class: "numeros" }, ...Array.from({ length: 15 }, (_, i) => escrever(px(i), 88, String(i)))),
    escrever(px(3), 116, "ácido"), escrever(px(7), 116, "neutro"), escrever(px(11), 116, "básico"),
    svg("path", { d: `M${x} 48L${x - 8} 34H${x + 8}Z`, class: "ponto" }),
    escrever(Math.min(L - meia, Math.max(meia, x)), 24, nome, { classe: "nome" }),
  ];
  return figura(L, A, `Escala de pH, de 0 a 14, com o valor ${curto(ph)}`, partes, "Quanto mais forte a cor, mais ácido (vermelho) ou mais básico (azul). A cada unidade para a esquerda, a concentração de H⁺ fica 10 vezes maior.");
}

/* ---------- compostos orgânicos ---------- */

// cadeia: átomos da esquerda para a direita, com o que está acima e abaixo; ordens: 1, 2 ou 3 traços entre eles.
export function estrutura(funcao, n) {
  const H = { s: "H", ordem: 1 };
  const O = { s: "O", ordem: 2 };
  const cadeia = Array.from({ length: n }, () => ({ s: "C", cima: H, baixo: H }));
  const ordens = Array(n - 1).fill(1);
  const juntar = (atomo) => { cadeia.push(atomo); ordens.push(1); };
  if (funcao === "alceno" || funcao === "alcino") {
    ordens[0] = funcao === "alceno" ? 2 : 3;
    for (const c of cadeia.slice(0, 2)) {
      delete c.baixo;
      if (funcao === "alcino") delete c.cima;
    }
  }
  const comCarbonila = { aldeido: n - 1, acido: n - 1, amida: n - 1, cetona: 1 }[funcao];
  if (comCarbonila !== undefined) cadeia[comCarbonila] = { s: "C", cima: O };
  if (funcao === "alcool" || funcao === "acido") juntar({ s: "O" });
  if (funcao === "amina") juntar({ s: "N", cima: H });
  if (funcao === "amida") juntar({ s: "N", baixo: H });
  return { cadeia: [{ s: "H" }, ...cadeia, { s: "H" }], ordens: [1, ...ordens, 1] };
}

function tracosDaLigacao(x1, y1, x2, y2, ordem) {
  const desvios = { 1: [0], 2: [-3, 3], 3: [-5, 0, 5] }[ordem];
  return desvios.map((d) => (y1 === y2 ? `M${x1} ${y1 + d}H${x2}` : `M${x1 + d} ${y1}V${y2}`)).join("");
}

const LEGENDA_DA_CADEIA = "Cada traço é uma ligação, e todo carbono faz 4.";

function desenharAnel(n) {
  const [L, A, R] = [telaEstreita() ? 360 : 600, 290, 112];
  const vertices = Array.from({ length: n }, (_, i) => {
    const angulo = -Math.PI / 2 + (2 * Math.PI * i) / n;
    return [L / 2 + R * Math.cos(angulo), A / 2 + (n === 3 ? 20 : 0) + R * Math.sin(angulo)];
  });
  return figura(L, A, `Anel com ${n} grupos CH₂`, [svg("polygon", { points: vertices.map((v) => v.join(",")).join(" "), class: "contorno" }),
    ...vertices.map(([x, y]) => escrever(x, y + 6, "CH₂", { classe: "atomo" }))], "Cada lado do anel é uma ligação simples entre dois carbonos.");
}

function desenharComposto({ funcao, carbonos }) {
  if (funcao === "cicloalcano") return desenharAnel(carbonos);
  const { cadeia, ordens } = estrutura(funcao, carbonos);
  const [L, A, y, afastado] = [telaEstreita() ? 360 : 600, 150, 75, 44];
  const passo = Math.min(46, (L - 28) / (cadeia.length - 1));
  const px = (i) => L / 2 + (i - (cadeia.length - 1) / 2) * passo;
  // As ligações duplas e triplas e as do O e do N definem o tipo do composto.
  const [tracos, doGrupo, letras] = [[], [], []];
  const ligar = (ordem, a, b, ...pontos) => (ordem > 1 || /[ON]/.test(a + b) ? doGrupo : tracos).push(tracosDaLigacao(...pontos, ordem));
  cadeia.forEach(({ s, cima, baixo }, i) => {
    if (i) ligar(ordens[i - 1], cadeia[i - 1].s, s, px(i - 1), y, px(i), y);
    letras.push(escrever(px(i), y + 5, s, { classe: "atomo" }));
    for (const [vizinho, lado] of [[cima, -1], [baixo, 1]]) {
      if (!vizinho) continue;
      ligar(vizinho.ordem, s, vizinho.s, px(i), y, px(i), y + lado * afastado);
      letras.push(escrever(px(i), y + lado * afastado + 5, vizinho.s, { classe: "atomo" }));
    }
  });
  return figura(L, A, `Fórmula estrutural com ${carbonos} carbonos`, [linha(tracos.join("")), ...(doGrupo.length ? [linha(doGrupo.join(""), "traco cor-2")] : []), ...letras],
    doGrupo.length ? `${LEGENDA_DA_CADEIA} Em laranja, as ligações que definem este tipo de composto.` : LEGENDA_DA_CADEIA);
}

/* ---------- gráficos nos eixos ---------- */

// Grandezas que não são negativas: o zero fica perto da borda, com espaço para os números do eixo.
const desdeZero = (maximo) => [-0.08 * maximo, 1.12 * maximo];

// Temperatura e quantidade constantes: P·V não muda.
function isoterma(_, { p, v, t }) {
  const [x, y] = [desdeZero(2.4 * v), desdeZero(2.1 * p)];
  return montar({
    x, y, curvas: [{ nome: `gás a ${curto(t)} K`, trechos: tracar((q) => (q > 0 ? (p * v) / q : NaN), x, y, [0]) }],
    pontos: [ponto(v, p, "A", "o gás da conta"), ponto(v / 2, 2 * p, "B", "metade do volume, dobro da pressão", true)],
    auxiliares: [[[v, 0], [v, p]], [[0, p], [v, p]]],
    nomesDosEixos: ["V (L)", "P (atm)"],
    notas: ["Na mesma temperatura, comprimir o gás aumenta a pressão."],
  });
}

function decaimento(_, { inicial, tempo, meia_vida: meia }) {
  const [x, y] = [desdeZero(Math.max(tempo, 3 * meia)), desdeZero(inicial)];
  const f = (t) => (t >= 0 ? inicial * 2 ** (-t / meia) : NaN);
  return montar({
    x, y, curvas: [{ nome: "quantidade ao longo do tempo", trechos: tracar(f, x, y, [], [0]) }],
    pontos: [ponto(tempo, f(tempo), "A", "a quantidade depois do tempo t"), ponto(meia, inicial / 2, "P", "após uma meia-vida, resta a metade", true)],
    auxiliares: [[[meia, 0], [meia, inicial / 2]], [[0, inicial / 2], [meia, inicial / 2]]],
    nomesDosEixos: ["tempo", "quantidade"],
  });
}

// pH ao pingar base no ácido, com os dois fortes. Volumes na mesma unidade; h e oh em mol/L.
export function phDaTitulacao(h, va, oh, vb) {
  const excesso = (h * va - oh * vb) / (va + vb);
  const raiz = Math.sqrt(excesso * excesso + 4e-14);
  // As duas formas evitam subtrair números quase iguais.
  return excesso >= 0 ? -Math.log10((excesso + raiz) / 2) : 14 + Math.log10((raiz - excesso) / 2);
}

function titulacao(_, { ca, va, x: hs, cb, vb, y: ohs }) {
  const [h, oh] = [ca * hs, cb * ohs];
  const f = (v) => (v >= 0 ? phDaTitulacao(h, va, oh, v) : NaN);
  // Muito diluídas, as soluções quase não mudam o pH; muito concentradas, saem da escala.
  if (f(0) > 6 || f(0) < -1 || f(2 * vb) < 8 || f(2 * vb) > 15) return undefined;
  const x = desdeZero(2 * vb);
  const y = [Math.min(0, f(0)) - 1.4, Math.max(14, f(2 * vb)) + 1.4];
  const perto = Array.from({ length: 60 }, (_, k) => 0.75 ** k * vb * 0.05).flatMap((d) => [vb - d, vb + d]);
  return montar({
    x, y, curvas: [{ nome: "pH", trechos: tracar(f, x, y, [], [0, ...perto]) }],
    pontos: [ponto(vb, 7, "E", "ponto de equivalência, com mols iguais de H⁺ e OH⁻")],
    auxiliares: [[[vb, 0], [vb, 7]], [[0, 7], [vb, 7]]],
    nomesDosEixos: ["base (mL)", "pH"],
    notas: ["A curva é a da base sendo pingada no ácido, os dois fortes, a 25 °C. Perto de E, o pH muda de repente."],
  });
}

function variacaoDaConcentracao(_, { dc, t }) {
  const [x, y] = [desdeZero(1.4 * t), desdeZero(1.4 * dc)];
  return montar({
    x, y, curvas: [{ nome: "variação média", trechos: [[[0, 0], [1.4 * t, 1.4 * dc]]] }],
    pontos: [ponto(t, dc, "A", "variação no intervalo Δt")],
    auxiliares: [[[t, 0], [t, dc]], [[0, dc], [t, dc]]],
    nomesDosEixos: ["Δt (min)", "Δ[X] (mol/L)"],
    notas: ["Quanto mais inclinada a reta, mais rápida é a reação."],
  });
}

// Só a primeira concentração varia; as outras ficam como foram digitadas.
function efeitoDaConcentracao({ concentracoes: [a], ordens: [ordem] }, { velocidade: v }) {
  const [x, y] = [desdeZero(2.2 * a), desdeZero(v * 2 ** ordem * 1.1)];
  const vezes = 2 ** ordem;
  const efeito = vezes === 1 ? "v não muda" : `v fica ${curto(vezes)} vezes maior`;
  return montar({
    x, y, curvas: [{ nome: "v conforme [A]", trechos: tracar((c) => (c > 0 ? v * (c / a) ** ordem : NaN), x, y) }],
    pontos: [ponto(a, v, "P", "a conta feita"), ponto(2 * a, v * vezes, "D", `com o dobro de [A], ${efeito}`, true)],
    auxiliares: [[[a, 0], [a, v]], [[2 * a, 0], [2 * a, v * vezes]]],
    nomesDosEixos: ["[A] (mol/L)", "v"],
  });
}

function caminhoDasEmissoes(_, { inicial, final, alfas, betas }) {
  const passos = [[inicial.z, inicial.a]];
  for (let i = 0; i < alfas; i++) passos.push([passos.at(-1)[0] - 2, passos.at(-1)[1] - 4]);
  for (let i = 0; i < betas; i++) passos.push([passos.at(-1)[0] + 1, passos.at(-1)[1]]);
  const [x, y] = [janela(passos.map((p) => p[0]), 0.35, 3), janela(passos.map((p) => p[1]), 0.3, 3)];
  const [largo, alto] = [x[1] - x[0], y[1] - y[0]];
  const aposAlfas = passos[alfas];
  return montar({
    x, y,
    // Beta vem primeiro para ficar em azul: ela é um elétron.
    curvas: [betas && { nome: "emissões β", cor: 1, trechos: [passos.slice(alfas)] }, alfas && { nome: "emissões α", cor: 2, trechos: [passos.slice(0, alfas + 1)] }].filter(Boolean),
    pontos: [ponto(inicial.z, inicial.a, inicial.nome, "núcleo inicial", true), ponto(final.z, final.a, final.nome, "núcleo final")],
    textos: [
      ...(alfas ? [{ x: (inicial.z + aposAlfas[0]) / 2 - largo * 0.05, y: (inicial.a + aposAlfas[1]) / 2 + alto * 0.05, texto: `${alfas} α` }] : []),
      ...(betas ? [{ x: (aposAlfas[0] + final.z) / 2, y: final.a - alto * 0.07, texto: `${betas} β` }] : []),
    ],
    nomesDosEixos: ["Z", "A"],
    notas: ["Cada α desce 4 em A e volta 2 em Z; cada β avança 1 em Z. A ordem real das emissões pode ser outra."],
  });
}

// Gráficos em um par de eixos: (corpo, valores, proporcao) => o objeto descrito em plano.js.
export const FUNCOES = {
  clapeyron: isoterma,
  "meia-vida": decaimento,
  titulacao,
  "velocidade-media-reacao": variacaoDaConcentracao,
  "lei-da-velocidade": efeitoDaConcentracao,
  "emissoes-radioativas": caminhoDasEmissoes,
};

// Desenhos próprios em SVG, abaixo do resultado: (corpo, valores) => figure.
export const DESENHOS = {
  "particulas-do-atomo": desenharParticulas,
  "distribuicao-eletronica": desenharCamadas,
  "massa-atomica": desenharIsotopos,
  "mistura-de-gases": desenharGases,
  "massa-molar": desenharComposicao,
  estequiometria: desenharLimitante,
  "formula-ionica": desenharIons,
  solubilidade: desenharSolubilidade,
  diluicao: desenharDiluicao,
  "mistura-de-solucoes": desenharMistura,
  termoquimica: desenharTermoquimica,
  "energia-de-ligacao": desenharLigacoes,
  "lei-de-hess": desenharHess,
  pilha: desenharPilha,
  "energia-de-ativacao": desenharAtivacao,
  ph: escalaDePh,
  "hidrolise-de-sais": escalaDePh,
  "compostos-organicos": desenharComposto,
  combustiveis: desenharCombustiveis,
};

// Desenhos com letras, mostrados antes da conta: (modo) => figure com a classe "grafico generico".
export const GENERICOS = {
  "distribuicao-eletronica": diagramaDePauling,
  "energia-de-ativacao": ativacaoGenerica,
};
