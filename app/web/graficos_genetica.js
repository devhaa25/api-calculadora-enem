// Gráficos e desenhos de Genética. As contas, exportadas, são testadas com node.
import { curto } from "./desenhos.js";
import { espalhar, montar, ponto } from "./plano.js";
import { barras, criar, quadro, svg, telaEstreita } from "./svg.js";

const largura = () => (telaEstreita() ? 360 : 600);
const escrever = (x, y, conteudo, ancora = "middle", classe) => svg("text", { x, y, style: `text-anchor: ${ancora}`, class: classe }, ...[conteudo].flat());
const linha = (d, classe = "traco") => svg("path", { d, class: classe });
const figura = (imagem, ...legenda) => criar("figure", "grafico", imagem, criar("figcaption", "", ...legenda.map((frase) => criar("p", "", frase))));

/* ---------- chances em barras ---------- */

export const emNumero = (fracao) => {
  const [a, b = 1] = fracao.split("/").map(Number);
  return a / b;
};
export const comPorcentagem = (fracao) => `${fracao} (${curto(100 * emNumero(fracao))}%)`;

// fracoes: { "A_B_": "9/16", … }, como a API devolve.
const barrasDeChances = (fracoes, descricao, legenda, encurtar = (nome) => nome) =>
  barras(Object.entries(fracoes).map(([nome, f]) => ({ nome: encurtar(nome), valor: emNumero(f), texto: comPorcentagem(f) })), descricao, legenda);

const semExplicacao = (nome) => nome.replace(/ \(.*\)$/, "");

// Barras com algumas em destaque, para distribuições. itens: [{ nome, valor, texto, forte }].
function distribuicaoEmBarras(itens, descricao, ...legenda) {
  const L = largura();
  const alto = itens.length > 9 ? 25 : 34;
  const margem = 14;
  const inicio = margem + Math.max(...itens.map((i) => i.nome.length)) * 8.5 + 8;
  const fim = L - margem - Math.max(...itens.map((i) => i.texto.length)) * 8.5 - 8;
  const maior = Math.max(...itens.map((i) => i.valor)) || 1;
  const partes = itens.flatMap(({ nome, valor, texto, forte }, i) => {
    const [y, comprimento] = [margem + i * alto, ((fim - inicio) * valor) / maior];
    return [escrever(inicio - 8, y + alto / 2 + 5, nome, "end"),
      svg("rect", { x: inicio, y: y + 4, width: Math.max(comprimento, 1), height: alto - 8, class: forte ? "barra destacada" : "barra" }),
      escrever(inicio + comprimento + 8, y + alto / 2 + 5, texto, "start")];
  });
  return figura(quadro(L, 2 * margem + itens.length * alto, `${descricao}. ${itens.map((i) => `${i.nome}: ${i.texto}`).join("; ")}.`, ...partes), ...legenda);
}

/* ---------- mitose e meiose ---------- */

export function etapasDaDivisao(tipo, total) {
  const metade = total / 2;
  const inicio = [
    { nome: "Início (G1)", celulas: 1, cromossomos: total, duplicados: false, dna: total },
    { nome: "Duplicação", celulas: 1, cromossomos: total, duplicados: true, dna: 2 * total },
  ];
  if (tipo === "mitose") return [...inicio, { nome: "Mitose", celulas: 2, cromossomos: total, duplicados: false, dna: total }];
  return [...inicio,
    { nome: "Meiose I", celulas: 2, cromossomos: metade, duplicados: true, dna: total },
    { nome: "Meiose II", celulas: 4, cromossomos: metade, duplicados: false, dna: metade }];
}

function desenharDivisao({ tipo, cromossomos }) {
  const etapas = etapasDaDivisao(tipo, cromossomos);
  const L = largura();
  const [esquerda, r, alto] = telaEstreita() ? [130, 25, 92] : [170, 32, 106];
  const centro = (i, n) => esquerda + ((L - esquerda - 8) * (i + 0.5)) / n;
  const altura = (e) => 14 + r + e * alto;
  const cromossomo = (x, y, duplicado) => linha(duplicado ? `M${x - 5} ${y - 7}L${x + 5} ${y + 7}M${x + 5} ${y - 7}L${x - 5} ${y + 7}` : `M${x} ${y - 7}V${y + 7}`);
  const partes = etapas.flatMap((etapa, e) => {
    const y = altura(e);
    const antes = e ? etapas[e - 1].celulas : 0;
    return [
      escrever(12, y - 2, etapa.nome, "start", "nome-da-etapa"),
      escrever(12, y + 18, `DNA: ${etapa.dna}`, "start"),
      ...Array.from({ length: etapa.celulas }, (_, i) => {
        const x = centro(i, etapa.celulas);
        const origem = antes && centro(Math.floor((i * antes) / etapa.celulas), antes);
        return svg("g", {}, ...(antes ? [linha(`M${origem} ${altura(e - 1) + r}L${x} ${y - r}`, "eixo")] : []),
          svg("circle", { cx: x, cy: y, r, class: "traco cheio" }), escrever(x, y - 1, String(etapa.cromossomos)), cromossomo(x, y + 13, etapa.duplicados));
      }),
    ];
  });
  return figura(quadro(L, altura(etapas.length - 1) + r + 14, `Etapas da ${tipo}. ${etapas.map((e) => `${e.nome}: ${e.celulas} célula(s) com ${e.cromossomos} cromossomos e ${e.dna} moléculas de DNA cada`).join("; ")}.`, ...partes),
    "Cada linha mostra o fim da etapa, com o número de cromossomos dentro das células. O sinal X indica cromossomos duplicados, com 2 cromátides, e o traço, cromossomos simples.",
    "DNA: moléculas em cada célula.");
}

/* ---------- códons e aminoácidos ---------- */

const trincas = (sequencia) => sequencia.match(/.{3}/g) ?? [];
const complementar = (sequencia, pares) => [...sequencia].map((base) => pares[base]).join("");
const PARA_DNA = { A: "T", U: "A", C: "G", G: "C" };
const PARA_RNA = { A: "U", U: "A", C: "G", G: "C" };

// Uma coluna para cada códon traduzido e, no fim, o de parada.
export function codonsAlinhados({ fita = "molde" }, { codons, aminoacidos, codon_de_parada: parada }) {
  const lidos = [...codons, ...(parada ? [parada] : [])];
  const aminos = [...aminoacidos, ...(parada ? ["parada"] : [])];
  const outra = fita === "rnam" ? { nome: "anticódon", celulas: lidos.map((c) => complementar(c, PARA_RNA)) } : { nome: "DNA molde", celulas: lidos.map((c) => complementar(c, PARA_DNA)) };
  // O códon de parada não tem RNAt.
  if (fita === "rnam" && parada) outra.celulas[outra.celulas.length - 1] = "";
  const rnam = { nome: "RNAm", celulas: lidos };
  const proteina = { nome: "aminoácido", celulas: aminos, redondo: true };
  return fita === "rnam" ? [rnam, outra, proteina] : [outra, rnam, proteina];
}

const MAXIMO_DE_CODONS = 18;

// linhas: [{ nome, celulas, fortes, redondo }]. Sequências longas continuam no bloco de baixo.
function tiras(linhas, descricao, ...legenda) {
  const L = largura();
  const [margem, nomes, coluna, alto] = telaEstreita() ? [6, 88, 62, 32] : [12, 96, 60, 32];
  const porBloco = Math.floor((L - 2 * margem - nomes) / coluna);
  const total = Math.max(...linhas.map((l) => l.celulas.length));
  const n = Math.min(total, MAXIMO_DE_CODONS);
  const altoDoBloco = linhas.length * alto + 18;
  const blocos = Math.ceil(n / porBloco);
  const partes = Array.from({ length: blocos }, (_, b) => linhas.flatMap(({ nome, celulas, fortes = [], redondo }, k) => {
    const y = 14 + b * altoDoBloco + k * alto;
    return [escrever(margem, y + 20, nome, "start"), ...celulas.slice(b * porBloco, Math.min(n, (b + 1) * porBloco)).flatMap((texto, i) => {
      if (!texto) return [];
      const x = margem + nomes + i * coluna;
      return [svg("rect", { x: x + 1, y: y + 1, width: coluna - 2, height: alto - 4, rx: redondo ? 13 : 2, class: fortes[b * porBloco + i] ? "celula-de-codon destacada" : "celula-de-codon" }), escrever(x + coluna / 2, y + 20, texto)];
    })];
  })).flat();
  return figura(quadro(L, 14 + blocos * altoDoBloco, `${descricao}. ${linhas.map((l) => `${l.nome}: ${l.celulas.slice(0, n).filter(Boolean).join(" ")}`).join("; ")}.`, ...partes),
    ...legenda, ...(total > n ? [`O desenho mostra só os ${n} primeiros códons, de ${total}.`] : []));
}

const desenharSintese = (corpo, valores) => tiras(codonsAlinhados(corpo, valores), "Códons alinhados", "Cada coluna é um códon. " + (corpo.fita === "rnam"
  ? "O RNAm está no sentido 5' → 3', e os anticódons do RNAt, no 3' → 5'."
  : "A fita molde está no sentido 3' → 5', e o RNAm, no 5' → 3'."));

export function comparacaoDeCodons(corpo, { original, mutada }) {
  const ler = (sequencia, aminos) => trincas(sequencia.replace(/[\s-]/g, "").toUpperCase().replaceAll("T", "U")).slice(0, aminos.length);
  const [antes, depois] = [ler(corpo.original, original), ler(corpo.mutada, mutada)];
  const mudou = (a, b) => b.map((valor, i) => valor !== a[i]);
  return [
    { nome: "original", celulas: antes },
    { nome: "", celulas: original, redondo: true },
    { nome: "mutada", celulas: depois, fortes: mudou(antes, depois) },
    { nome: "", celulas: mutada, fortes: mudou(original, mutada), redondo: true },
  ];
}

/* ---------- PCR ---------- */

const CICLOS_MOSTRADOS = 8;
// Até 1 bilhão, o número inteiro; depois, em potência de 10.
const contagem = (n) => (n < 1e9 ? String(n) : curto(n));

export function ciclosDaPcr({ iniciais, ciclos }) {
  const primeiro = Math.max(0, ciclos - CICLOS_MOSTRADOS + 1);
  return Array.from({ length: ciclos - primeiro + 1 }, (_, i) => {
    const ciclo = primeiro + i;
    const valor = (iniciais ?? 1) * 2 ** ciclo;
    return { nome: ciclo ? `ciclo ${ciclo}` : "início", valor, texto: contagem(valor) };
  });
}

function desenharPcr(corpo) {
  const itens = ciclosDaPcr(corpo);
  return barras(itens, "Moléculas de DNA em cada ciclo", `Cada barra tem o dobro da anterior.${corpo.ciclos >= CICLOS_MOSTRADOS ? ` Aparecem só os ${CICLOS_MOSTRADOS} últimos ciclos.` : ""}`);
}

/* ---------- teste de paternidade ---------- */

// Uma linha por tamanho de banda, da maior para a menor, como no gel.
export function bandasDoGel({ mae, filho, suposto_pai: pai }, { paternas, ausentes }) {
  const tamanhos = [...new Set([...mae, ...filho, ...pai])].sort((a, b) => b - a);
  return tamanhos.map((tamanho) => ({
    tamanho, mae: mae.includes(tamanho), filho: filho.includes(tamanho), pai: pai.includes(tamanho),
    paterna: paternas.includes(tamanho), ausente: ausentes.includes(tamanho),
  }));
}

function desenharGel(corpo, valores) {
  const linhas = bandasDoGel(corpo, valores);
  const L = largura();
  const esquerda = Math.min(100, Math.max(...linhas.map((l) => curto(l.tamanho).length)) * 8.5 + 16);
  const colunas = [["mãe", "mae"], ["filho", "filho"], ["suposto pai", "pai"]];
  const passo = (L - esquerda - 8) / 3;
  const [topo, alto, meia] = [44, linhas.length > 20 ? 20 : 28, Math.min(48, passo / 2 - 17)];
  const A = topo + linhas.length * alto + 12;
  const x = (c) => esquerda + passo * (c + 0.5);
  const partes = [
    ...colunas.flatMap(([nome], c) => [escrever(x(c), 26, nome), svg("rect", { x: x(c) - meia - 5, y: topo - 6, width: 2 * meia + 10, height: linhas.length * alto + 10, class: "traco" })]),
    ...linhas.flatMap((l, i) => {
      const y = topo + i * alto + alto / 2;
      const banda = (c, classe) => svg("rect", { x: x(c) - meia, y: y - 5, width: 2 * meia, height: 10, class: classe });
      return [escrever(esquerda - 10, y + 5, curto(l.tamanho), "end"),
        ...(l.paterna ? [linha(`M${x(1) + meia + 5} ${y}H${x(2) - meia - 5}`, "traco escondido")] : []),
        ...colunas.flatMap(([, quem], c) => (l[quem] ? [banda(c, l.paterna ? "barra destacada" : "barra")] : [])),
        ...(l.ausente ? [banda(2, "traco escondido")] : [])];
    }),
  ];
  const notas = valores.paternas.length ? ["As bandas escuras do filho não existem na mãe: só podem vir do pai."] : ["Todas as bandas do filho existem na mãe, então não há banda para comparar com o suposto pai."];
  if (valores.ausentes.length) notas.push("O contorno tracejado é a banda que falta no suposto pai.");
  return figura(quadro(L, A, `Bandas de DNA. ${linhas.map((l) => `${curto(l.tamanho)}: ${colunas.filter(([, q]) => l[q]).map(([nome]) => nome).join(", ")}`).join("; ")}.`, ...partes),
    notas.join(" "), "As bandas maiores ficam no alto. As distâncias entre elas estão fora de escala.");
}

/* ---------- gametas ---------- */

// "bBAa" vira ["Aa", "Bb"]: o dominante primeiro e os genes em ordem alfabética.
export const separarGenes = (texto) => (texto.replace(/\s/g, "").match(/../g) ?? []).map((p) => [...p].sort().join("")).sort((a, b) => a.toUpperCase().localeCompare(b.toUpperCase()));

const MAXIMO_NA_ARVORE = { genes: 5, gametas: 16 };

// Nós da árvore de gametas, por gene: { alelo, y, pai }, com y de 0 a (quantidade de gametas - 1).
export function arvoreDeGametas(genotipo) {
  const genes = separarGenes(genotipo).map((par) => [...new Set(par)]);
  const total = genes.reduce((n, alelos) => n * alelos.length, 1);
  if (genes.length > MAXIMO_NA_ARVORE.genes || total > MAXIMO_NA_ARVORE.gametas) return undefined;
  let nos = [{ gameta: "", inicio: 0, tamanho: total }];
  const niveis = genes.map((alelos) => {
    nos = nos.flatMap((no, pai) => alelos.map((alelo, i) => {
      const tamanho = no.tamanho / alelos.length;
      const inicio = no.inicio + i * tamanho;
      return { alelo, gameta: no.gameta + alelo, pai, inicio, tamanho, y: inicio + (tamanho - 1) / 2 };
    }));
    return nos;
  });
  return { total, niveis, gametas: nos.map((no) => no.gameta) };
}

function desenharArvore(genotipo, legenda) {
  const arvore = arvoreDeGametas(genotipo);
  if (!arvore) return undefined;
  const { total, niveis, gametas } = arvore;
  const L = largura();
  const alto = 30;
  const passo = Math.min(telaEstreita() ? 62 : 100, (L - 110) / niveis.length);
  const A = Math.max(total * alto, 40) + 20;
  const y = (v) => A / 2 + (v - (total - 1) / 2) * alto;
  const x = (nivel) => 26 + nivel * passo;
  const partes = niveis.flatMap((nos, k) => nos.flatMap((no) => {
    const de = k ? niveis[k - 1][no.pai].y : (total - 1) / 2;
    return [linha(`M${x(k) + (k ? 12 : 0)} ${y(de)}L${x(k + 1) - 12} ${y(no.y)}`, "eixo"), escrever(x(k + 1), y(no.y) + 5, no.alelo)];
  }));
  const fim = x(niveis.length);
  partes.push(svg("circle", { cx: x(0), cy: y((total - 1) / 2), r: 4, class: "ponto" }),
    ...gametas.flatMap((g, i) => [linha(`M${fim + 13} ${y(i)}H${fim + 27}`, "traco escondido"), escrever(fim + 33, y(i) + 5, g, "start", "gameta")]));
  return figura(quadro(L, A, `Gametas de ${separarGenes(genotipo).join("")}: ${gametas.join(", ")}.`, ...partes),
    `${legenda}: cada caminho, da esquerda para a direita, forma um gameta${total > 1 ? `, com chance de 1/${total}` : ""}.`);
}

function desenharGametas({ genotipo, genotipo2 }) {
  const nomes = [genotipo, genotipo2].filter(Boolean).map((g) => separarGenes(g).join(""));
  const iguais = nomes.length === 2 && nomes[0] === nomes[1];
  const desenhos = (iguais ? [nomes[0]] : nomes).map((nome) => desenharArvore(nome, iguais ? `Os dois indivíduos, ${nome}` : `Indivíduo ${nome}`)).filter(Boolean);
  return desenhos.length ? criar("div", "", ...desenhos) : undefined;
}

/* ---------- heredogramas ---------- */

// Círculo: mulher; quadrado: homem; losango: sexo não informado.
// estado: "cheio" (tem a característica), "meio" (portador), "ponto" (portadora de gene no X) ou undefined.
function pessoa(x, y, sexo, estado, r = 17) {
  const classe = estado === "cheio" ? "pessoa cheia" : "pessoa";
  const contorno = sexo === "mulher" ? svg("circle", { cx: x, cy: y, r, class: classe })
    : sexo === "homem" ? svg("rect", { x: x - r, y: y - r, width: 2 * r, height: 2 * r, class: classe })
      : svg("path", { d: `M${x} ${y - r - 3}L${x + r + 3} ${y}L${x} ${y + r + 3}L${x - r - 3} ${y}Z`, class: classe });
  const metade = sexo === "mulher" ? `M${x} ${y - r}A${r} ${r} 0 0 1 ${x} ${y + r}Z` : `M${x} ${y - r}H${x + r}V${y + r}H${x}Z`;
  return svg("g", {}, contorno, ...(estado === "meio" ? [svg("path", { d: metade, class: "pessoa cheia" })] : []),
    ...(estado === "ponto" ? [svg("circle", { cx: x, cy: y, r: 5, class: "ponto" })] : []));
}

const SITUACAO = {
  afetado: ["cheio", "aa"], portador: ["meio", "Aa"], sem_historico: [undefined, "AA"], irmao_afetado: [undefined, "Aa (2/3)", "ou AA (1/3)"],
};

function desenharAconselhamento({ mae, pai }, { afetado, portador }) {
  const L = largura();
  const comAvos = [mae, pai].includes("irmao_afetado");
  const y = comAvos ? 150 : 34;
  const filho = y + 90;
  const lados = [[L * 0.3, "mulher", mae, -1], [L * 0.7, "homem", pai, 1]];
  const partes = [linha(`M${lados[0][0]} ${y}H${lados[1][0]}M${L / 2} ${y}V${filho}`)];
  for (const [x, sexo, situacao, lado] of lados) {
    if (situacao === "irmao_afetado") {
      // Os avós são Aa × Aa, porque são normais e tiveram um filho aa.
      const [irmao, meio] = [x + lado * 66, x + lado * 33];
      partes.push(linha(`M${meio - 27} 46H${meio + 27}M${meio} 46V${y - 46}M${x} ${y}V${y - 46}H${irmao}V${y}`),
        pessoa(meio - 27, 46, "mulher", "meio", 13), pessoa(meio + 27, 46, "homem", "meio", 13), escrever(meio - 27, 24, "Aa"), escrever(meio + 27, 24, "Aa"),
        pessoa(irmao, y, "outro", "cheio", 13), escrever(irmao, y - 24 + 60, "aa"));
    }
    const [estado, ...genotipos] = SITUACAO[situacao];
    // Com o irmão ao lado, o texto vai um pouco para dentro.
    partes.push(pessoa(x, y, sexo, estado), ...genotipos.map((g, i) => escrever(x - (genotipos.length > 1 ? lado * 12 : 0), y + 38 + i * 19, g)));
  }
  const porcento = (v) => `${curto(100 * v)}%`;
  partes.push(pessoa(L / 2, filho, "outro"), escrever(L / 2, filho + 5, "?"), escrever(L / 2, filho + 42, `aa: ${porcento(afetado)}`), escrever(L / 2, filho + 62, `Aa: ${porcento(portador)}`));
  const notas = [];
  if ([mae, pai].includes("afetado") || comAvos) notas.push("todo pintado: tem a doença (aa)");
  if ([mae, pai].includes("portador") || comAvos) notas.push("metade pintada: portador (Aa)");
  return figura(quadro(L, filho + 78, `Heredograma. Filho afetado: ${porcento(afetado)}; portador: ${porcento(portador)}.`, ...partes),
    `Círculo: mulher; quadrado: homem; losango: sexo não informado${notas.map((n) => `; ${n}`).join("")}.`,
    ...(comAvos ? ["Os pais de quem tem irmão aa são normais, por isso são Aa × Aa."] : []));
}

const letrasDoX = (genotipo) => genotipo.replace(/\s/g, "").replace(/[XY]/g, (c, i) => (i % 2 === 0 ? "" : c));

// Os filhos possíveis: duas filhas e dois filhos homens, cada um com 1/4 de chance.
export function filhosLigadosAoX({ mae, pai, heranca = "recessiva" }) {
  const alelosDaMae = [...letrasDoX(mae)].sort();
  const [alelo] = letrasDoX(pai);
  const descrever = (sexo, alelos) => {
    const dominante = alelos.some((a) => a === a.toUpperCase());
    const afetado = dominante === (heranca === "dominante");
    return { sexo, alelos, estado: afetado ? "cheio" : heranca === "recessiva" && new Set(alelos).size > 1 ? "ponto" : undefined };
  };
  return {
    pais: [descrever("mulher", alelosDaMae), descrever("homem", [alelo])],
    filhos: [...alelosDaMae.map((a) => descrever("mulher", [a, alelo].sort())), ...alelosDaMae.map((a) => descrever("homem", [a]))],
  };
}

// O alelo fica sobrescrito no X: Xᴬ.
const genotipoDoX = ({ sexo, alelos }) => [...alelos.flatMap((a, i) => [svg("tspan", { dy: i ? 6 : 0 }, "X"), svg("tspan", { dy: -6, style: "font-size: 12px" }, a)]),
  ...(sexo === "homem" ? [svg("tspan", { dy: 6 }, "Y")] : [])];

function casalComFilhos({ pais, filhos }, nomear, descricao, ...legenda) {
  const L = largura();
  const [y, yFilhos] = [54, 160];
  const x = (i) => L / 2 + (i - 1.5) * (telaEstreita() ? 84 : 120);
  const casal = [L / 2 - 62, L / 2 + 62];
  const partes = [
    linha(`M${casal[0]} ${y}H${casal[1]}M${L / 2} ${y}V${yFilhos - 48}M${x(0)} ${yFilhos}V${yFilhos - 48}H${x(3)}V${yFilhos}M${x(1)} ${yFilhos - 48}V${yFilhos}M${x(2)} ${yFilhos - 48}V${yFilhos}`),
    ...pais.flatMap((p, i) => [pessoa(casal[i], y, p.sexo, p.estado), escrever(casal[i], y - 26, nomear(p), "middle", "genotipo")]),
    ...filhos.flatMap((f, i) => [pessoa(x(i), yFilhos, f.sexo, f.estado), escrever(x(i), yFilhos + 40, nomear(f), "middle", "genotipo"), escrever(x(i), yFilhos + 62, "1/4")]),
  ];
  return figura(quadro(L, yFilhos + 76, descricao, ...partes), ...legenda);
}

const QUATRO = "Os quatro filhos são as possibilidades, cada uma com 1/4 de chance. Círculo: mulher; quadrado: homem";

function desenharLigadaAoX(corpo) {
  const familia = filhosLigadosAoX(corpo);
  const pessoas = [...familia.pais, ...familia.filhos];
  const texto = (p) => `${p.alelos.map((a) => `X${a}`).join("")}${p.sexo === "homem" ? "Y" : ""}`;
  return casalComFilhos(familia, genotipoDoX, `Heredograma: mãe ${texto(familia.pais[0])}, pai ${texto(familia.pais[1])}; filhos possíveis ${familia.filhos.map(texto).join(", ")}.`,
    `${QUATRO}${pessoas.some((p) => p.estado === "cheio") ? "; pintado: tem a característica" : ""}${pessoas.some((p) => p.estado === "ponto") ? "; ponto no centro: portadora" : ""}.`);
}

function desenharInfluencia({ tipo, pai_afetado: afetado }, valores) {
  if (tipo === "influenciada") {
    return barrasDeChances({ filhas: valores.afetadas_entre_filhas, "filhos homens": valores.afetados_entre_filhos, "no total": valores.afetados_total },
      "Chance de ter a característica", "Chance de ter a característica em cada grupo. Os genótipos são os mesmos nos dois sexos; o que muda é a manifestação.");
  }
  const homem = { sexo: "homem", estado: afetado === "nao" ? undefined : "cheio" };
  const mulher = { sexo: "mulher" };
  return casalComFilhos({ pais: [mulher, homem], filhos: [mulher, mulher, homem, homem] }, (p) => (p.sexo === "homem" ? "XY" : "XX"),
    `Heredograma de herança no cromossomo Y. O pai ${homem.estado ? "e todos os filhos homens têm" : "e os filhos homens não têm"} a característica.`,
    `${QUATRO}${homem.estado ? "; pintado: tem a característica" : ""}. O Y do pai vai para todos os filhos homens.`);
}

/* ---------- descendência ---------- */

export function chancesPorFilhos({ chance, filhos: n, sexo }) {
  const p = sexo && sexo !== "indiferente" ? chance / 2 : chance;
  let combinacoes = 1;
  return Array.from({ length: n + 1 }, (_, k) => {
    if (k) combinacoes = (combinacoes * (n - k + 1)) / k;
    return combinacoes * p ** k * (1 - p) ** (n - k);
  });
}

function desenharDescendencia(corpo) {
  const { chance, filhos: n, afetados: k, condicao = "qualquer_ordem", sexo = "indiferente" } = corpo;
  const comSexo = sexo !== "indiferente";
  const alvo = comSexo ? `${sexo} com a característica` : "com a característica";
  if (condicao !== "ordem_definida") {
    return distribuicaoEmBarras(chancesPorFilhos(corpo).map((valor, i) => ({ nome: String(i), valor, texto: `${curto(100 * valor)}%`, forte: condicao === "ao_menos" ? i >= k : i === k })),
      `Chance de cada quantidade de filhos ${alvo}`, `À esquerda, quantos dos ${n} filhos são o caso pedido (${alvo}). As barras escuras respondem à pergunta${condicao === "ao_menos" ? ": somadas, elas dão P" : ""}.`);
  }
  // Uma sequência de nascimentos: primeiro os k filhos pedidos, depois os outros.
  const L = largura();
  const porLinha = telaEstreita() ? 6 : 10;
  const [passo, alto] = [(L - 16) / porLinha, 100];
  const p = comSexo ? chance / 2 : chance;
  const partes = Array.from({ length: n }, (_, i) => {
    const naLinha = Math.min(porLinha, n - Math.floor(i / porLinha) * porLinha);
    const [x, y] = [L / 2 + ((i % porLinha) - (naLinha - 1) / 2) * passo, 52 + Math.floor(i / porLinha) * alto];
    return svg("g", {}, escrever(x, y - 26, `${i + 1}º`), pessoa(x, y, i < k && comSexo ? { menina: "mulher", menino: "homem" }[sexo] : "outro", i < k ? "cheio" : undefined, 15), escrever(x, y + 36, i < k ? "p" : "1 − p"));
  });
  return figura(quadro(L, Math.ceil(n / porLinha) * alto + 6, `Sequência de ${n} filhos: ${k} ${alvo} e ${n - k} dos outros casos.`, ...partes),
    `Uma das ordens possíveis. ${k ? `Pintado: ${alvo}. ` : ""}Aqui, p\u00a0=\u00a0${curto(100 * p)}% e 1\u00a0−\u00a0p\u00a0=\u00a0${curto(100 * (1 - p))}%: P é o produto de todas essas chances.`);
}

/* ---------- herança quantitativa ---------- */

function desenharQuantitativa({ calculo, alelos }, valores) {
  if (calculo === "cruzamento") {
    return barrasDeChances(valores.fenotipos, "Chance de cada quantidade de alelos aditivos", "Os filhos, agrupados pelo número de alelos aditivos.", (nome) => nome.match(/\d+ alelos?/)[0]);
  }
  return distribuicaoEmBarras(valores.classes.map((c) => ({ nome: `k = ${c.alelos}: ${curto(c.valor)}`, valor: emNumero(c.proporcao), texto: `${curto(100 * emNumero(c.proporcao))}%`, forte: c.alelos === alelos })),
    "Distribuição dos fenótipos", `Cada linha é um fenótipo: o número de alelos aditivos (k) e o valor. As porcentagens são as dos filhos de dois heterozigotos para todos os genes.${alelos === undefined ? "" : " A barra escura é o indivíduo pedido."}`);
}

/* ---------- ligação e mapa ---------- */

function desenharLigacao({ arranjo }, { gametas }) {
  const parentais = arranjo === "cis" ? ["AB", "ab"] : ["Ab", "aB"];
  const nomes = [...parentais, ...Object.keys(gametas).filter((g) => !parentais.includes(g))];
  return distribuicaoEmBarras(nomes.map((g) => ({ nome: `${g} ${parentais.includes(g) ? "(parental)" : "(recombinante)"}`, valor: gametas[g], texto: `${curto(gametas[g])}%`, forte: parentais.includes(g) })),
    "Gametas formados", "As barras escuras são os gametas parentais, sem permutação; as claras, os recombinantes.");
}

// O genitor, antes da conta: o par de homólogos com os alelos em cis ou em trans.
function cromossomosDoGenitor(arranjo) {
  const pares = arranjo === "trans" ? ["Ab", "aB"] : ["AB", "ab"];
  const partes = pares.flatMap((alelos, i) => {
    const y = 48 + i * 48;
    return [svg("rect", { x: 40, y: y - 6, width: 220, height: 12, rx: 6, class: "barra" }),
      ...[...alelos].flatMap((a, k) => [svg("path", { d: `M${95 + k * 110} ${y - 6}V${y + 6}`, class: "traco" }), escrever(95 + k * 110, y - 14, a)])];
  });
  return criar("figure", "grafico generico", quadro(300, 120, `Par de cromossomos homólogos ${pares.join(" e ")}.`, ...partes),
    criar("figcaption", "", arranjo === "trans" ? "Em trans, cada cromossomo tem um alelo dominante e um recessivo." : "Em cis, os dois alelos dominantes estão no mesmo cromossomo."));
}

const DISTANCIA_MINIMA = 34;
export function lugaresDoMapa([d1, d2], comprimento) {
  const certo = (comprimento * d1) / (d1 + d2);
  const meio = Math.min(comprimento - DISTANCIA_MINIMA, Math.max(DISTANCIA_MINIMA, certo));
  return { meio, foraDeEscala: Math.abs(meio - certo) > 1e-9 };
}

function desenharMapa(_, { ordem, distancias }) {
  const L = largura();
  const [inicio, fim, y] = [50, L - 50, 92];
  const { meio, foraDeEscala } = lugaresDoMapa(distancias, fim - inicio);
  const xs = [inicio, inicio + meio, fim];
  const cota = (a, b, altura) => linha(`M${a} ${altura - 5}V${altura + 5}M${a} ${altura}H${b}M${b} ${altura - 5}V${altura + 5}`, "eixo");
  const medida = (v) => `${curto(v)} UR`;
  // Os textos ficam no meio do trecho, sem passar da borda.
  const dentro = (x, texto) => Math.min(L - texto.length * 4.5 - 4, Math.max(texto.length * 4.5 + 4, x));
  const partes = [
    cota(inicio, fim, 40), escrever(L / 2, 28, medida(distancias[0] + distancias[1])),
    svg("rect", { x: 20, y: y - 7, width: L - 40, height: 14, rx: 7, class: "barra" }),
    ...xs.flatMap((x, i) => [linha(`M${x} ${y - 7}V${y + 7}`), escrever(x, y - 16, ordem[i], "middle", "nome")]),
    ...distancias.flatMap((d, i) => [cota(xs[i], xs[i + 1], 118), escrever(dentro((xs[i] + xs[i + 1]) / 2, medida(d)), 142, medida(d))]),
  ];
  return figura(quadro(L, 158, `Mapa: ${ordem[0]}, ${medida(distancias[0])}, ${ordem[1]}, ${medida(distancias[1])}, ${ordem[2]}.`, ...partes),
    foraDeEscala ? "Desenho fora de escala: uma distância é muito menor que a outra." : "Os genes no cromossomo, com as distâncias em escala.");
}

/* ---------- Hardy-Weinberg ---------- */

function hardyWeinberg(_, { p, genotipos }) {
  const x = [-0.09, 1.09];
  const curva = (f) => [espalhar(0, 1, 100, (v) => [v, f(v)])];
  return montar({
    x, y: [-0.13, 1.13],
    curvas: [{ nome: "AA = p²", trechos: curva((v) => v * v) }, { nome: "Aa = 2·p·q", trechos: curva((v) => 2 * v * (1 - v)) }, { nome: "aa = q²", trechos: curva((v) => (1 - v) ** 2) }],
    pontos: [ponto(p, genotipos.AA, "AA", "homozigotos dominantes"), ponto(p, genotipos.Aa, "Aa", "heterozigotos"), ponto(p, genotipos.aa, "aa", "homozigotos recessivos")],
    verticais: [{ em: p, nome: "p" }],
    nomesDosEixos: ["p", "frequência"],
    notas: ["Na linha tracejada, as três frequências somam 1."],
  });
}

/* ---------- ligação com graficos.js ---------- */

// Gráficos em um par de eixos: (corpo, valores, proporcao) => o objeto descrito em plano.js.
export const FUNCOES = { "hardy-weinberg": hardyWeinberg };

const TIPOS_DE_HERANCA = {
  incompleta: "O heterozigoto tem fenótipo próprio, intermediário: por isso são até três fenótipos.",
  codominancia: "O heterozigoto mostra as duas características: por isso são até três fenótipos.",
  letal_dominante: "Chances entre os que sobrevivem: AA fica de fora.",
  letal_recessivo: "Chances entre os que sobrevivem: aa fica de fora.",
};

// Desenhos próprios em SVG, abaixo do resultado: (corpo, valores) => figure.
export const DESENHOS = {
  "divisao-celular": desenharDivisao,
  chargaff: (_, { porcentagens, quantidades }) => barras(["A", "T", "C", "G"].map((b) => ({ nome: b, valor: porcentagens[b], texto: `${curto(porcentagens[b])}%${quantidades ? ` (${contagem(quantidades[b])})` : ""}` })),
    "Porcentagem de cada base", `As bases que formam par têm barras iguais: A com T, e C com G.${quantidades ? " Entre parênteses, a quantidade de bases." : ""}`),
  "sintese-proteica": desenharSintese,
  pcr: desenharPcr,
  "teste-de-paternidade": desenharGel,
  gametas: desenharGametas,
  cruzamento: (_, { fenotipos }) => barrasDeChances(fenotipos, "Chance de cada fenótipo", "Chance de cada fenótipo nos filhos. O sinal _ vale por qualquer alelo: A_ é AA ou Aa."),
  descendencia: desenharDescendencia,
  "aconselhamento-genetico": desenharAconselhamento,
  "dominancia-e-letais": ({ tipo }, { fenotipos }) => barrasDeChances(fenotipos, "Chance de cada fenótipo", TIPOS_DE_HERANCA[tipo], semExplicacao),
  "alelos-multiplos": (_, { fenotipos }) => barrasDeChances(fenotipos, "Chance de cada pelagem", "Chance de cada pelagem nos filhotes.", semExplicacao),
  "tipos-sanguineos": (_, { tipos }) => barrasDeChances(tipos, "Chance de cada tipo sanguíneo", "Chance de cada tipo sanguíneo em um filho do casal."),
  "interacao-genica": (_, { fenotipos }) => barrasDeChances(fenotipos, "Chance de cada fenótipo", "Chance de cada fenótipo nos filhos. O sinal _ vale por qualquer alelo.", (nome) => semExplicacao(nome).replace("com ao menos um dominante", "com dominante")),
  "heranca-quantitativa": desenharQuantitativa,
  "ligacao-genica": desenharLigacao,
  "mapa-genico": desenharMapa,
  "ligada-ao-sexo": desenharLigadaAoX,
  "influenciada-pelo-sexo": desenharInfluencia,
  "mutacao-genica": (corpo, valores) => tiras(comparacaoDeCodons(corpo, valores), "Comparação das sequências", "Cada coluna é um códon, com o aminoácido embaixo. O fundo cinza marca o que mudou na sequência mutada."),
};

// Desenhos com letras, mostrados antes da conta: (modo) => figure com a classe "grafico generico".
export const GENERICOS = { "ligacao-genica": cromossomosDoGenitor };
