// Gráficos e desenhos de Genética. As contas, exportadas, são testadas com node.
//
// Código de cores da matéria (cor-1 a cor-5, de estilo.css). A cor nunca aparece sem um rótulo, uma forma ou um traço que diga o mesmo:
//   bases                       A 1 (azul), T e U 2 (laranja), C 3 (verde), G 4 (roxo)
//   alelos e fenótipos          dominante 1 (azul), recessivo 2 (laranja), heterozigoto 3 (verde), mistura de genes sem cor
//   origem                      o que veio da mãe 1 (azul), o que veio do pai 2 (laranja); vale para bandas e cromossomos homólogos
//   partes de uma soma          1 (azul) e 2 (laranja), na PCR e no mapa gênico
//   quem tem a característica   5 (vermelho); portadores ficam na cor do texto, e o sexo é mostrado só pela forma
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

const SEM_COR = 0;
const [DOMINANTE, RECESSIVO, HETEROZIGOTO, AFETADO] = [1, 2, 3, 5];
const DA_BASE = { A: 1, T: 2, U: 2, C: 3, G: 4 };

const semExplicacao = (nome) => nome.replace(/ \(.*\)$/, "");

// "A_B_" só mostra dominantes; "aabb", só recessivos; "Aa", o heterozigoto; "A_bb" mistura os dois e fica sem cor.
export function corDoFenotipo(nome) {
  const genes = semExplicacao(nome);
  if (genes === "com ao menos um dominante") return DOMINANTE;
  if (!/^[A-Za-z_]+$/.test(genes) || genes === "demais") return SEM_COR;
  if (/^([a-z])\1$/i.test(genes) && genes[0] !== genes[1]) return HETEROZIGOTO;
  const [maiuscula, minuscula] = [/[A-Z]/.test(genes), /[a-z]/.test(genes)];
  return maiuscula && minuscula ? SEM_COR : maiuscula ? DOMINANTE : RECESSIVO;
}

// fracoes: { "A_B_": "9/16", … }, como a API devolve. cor(nome): a cor de cada barra.
const barrasDeChances = (fracoes, descricao, legenda, { encurtar = (nome) => nome, cor = corDoFenotipo } = {}) =>
  barras(Object.entries(fracoes).map(([nome, f]) => ({ nome: encurtar(nome), valor: emNumero(f), texto: comPorcentagem(f), cor: cor(nome) })), descricao, legenda);

// A frase das cores, só com as que aparecem nas barras.
function explicarCores(fracoes, { dominante = "só características dominantes", recessivo = "só recessivas", heterozigoto = "heterozigoto", mistura = "dominantes e recessivas" } = {}, cor = corDoFenotipo) {
  const usadas = new Set(Object.keys(fracoes).map(cor));
  const frases = [[DOMINANTE, `azul: ${dominante}`], [HETEROZIGOTO, `verde: ${heterozigoto}`], [SEM_COR, `cinza: ${mistura}`], [RECESSIVO, `laranja: ${recessivo}`]].filter(([c]) => usadas.has(c)).map(([, frase]) => frase);
  return frases.length > 1 ? ` ${(frases.join("; ") + ".").replace(/^./, (c) => c.toUpperCase())}` : "";
}

// Barras com algumas em destaque, para distribuições. itens: [{ nome, valor, texto, forte, cor, partes }]; partes, [[valor, cor], …], divide a barra.
function distribuicaoEmBarras(itens, descricao, ...legenda) {
  const L = largura();
  const alto = itens.length > 9 ? 25 : 34;
  const margem = 14;
  const inicio = margem + Math.max(...itens.map((i) => i.nome.length)) * 8.5 + 8;
  const fim = L - margem - Math.max(...itens.map((i) => i.texto.length)) * 8.5 - 8;
  const maior = Math.max(...itens.map((i) => i.valor)) || 1;
  const partes = itens.flatMap(({ nome, valor, texto, forte, cor = SEM_COR, partes: pedacos = [[valor, cor]] }, i) => {
    const escala = (v) => ((fim - inicio) * v) / maior;
    const [y, comprimento] = [margem + i * alto, escala(valor)];
    let x = inicio;
    return [escrever(inicio - 8, y + alto / 2 + 5, nome, "end"),
      ...pedacos.map(([v, c]) => {
        const pedaco = svg("rect", { x, y: y + 4, width: Math.max(escala(v), 1), height: alto - 8, class: `barra${forte ? " destacada" : ""} cor-${c}` });
        x += escala(v);
        return pedaco;
      }),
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

// O par de homólogos acompanhado no desenho: 1 veio da mãe e 2, do pai. Só a meiose I separa os dois.
export function homologosNaCelula(etapa, celula) {
  if (etapa === "Meiose I") return [celula + 1];
  if (etapa === "Meiose II") return [Math.floor(celula / 2) + 1];
  return [1, 2];
}

function desenharDivisao({ tipo, cromossomos }) {
  const etapas = etapasDaDivisao(tipo, cromossomos);
  const L = largura();
  const [esquerda, r, alto] = telaEstreita() ? [130, 25, 92] : [170, 32, 106];
  const centro = (i, n) => esquerda + ((L - esquerda - 8) * (i + 0.5)) / n;
  const altura = (e) => 14 + r + e * alto;
  const cromossomo = (x, y, duplicado, cor) => linha(duplicado ? `M${x - 5} ${y - 7}L${x + 5} ${y + 7}M${x + 5} ${y - 7}L${x - 5} ${y + 7}` : `M${x} ${y - 7}V${y + 7}`, `traco cromossomo cor-${cor}`);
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
          svg("circle", { cx: x, cy: y, r, class: "traco cheio" }), escrever(x, y - 1, String(etapa.cromossomos)), ...homologosNaCelula(etapa.nome, i).map((cor, _, par) => cromossomo(x + (par.length > 1 ? (cor - 1.5) * 18 : 0), y + 12, etapa.duplicados, cor)));
      }),
    ];
  });
  return figura(quadro(L, altura(etapas.length - 1) + r + 14, `Etapas da ${tipo}. ${etapas.map((e) => `${e.nome}: ${e.celulas} célula(s) com ${e.cromossomos} cromossomos e ${e.dna} moléculas de DNA cada`).join("; ")}.`, ...partes),
    `Cada linha mostra o fim da etapa. Dentro da célula estão o número de cromossomos e um par de homólogos como exemplo: em azul, o que veio da mãe; em laranja, o que veio do pai.${tipo === "meiose" ? " A meiose I separa os dois." : " Cada célula-filha recebe os dois."}`,
    "X: cromossomo duplicado, com 2 cromátides. Traço: cromossomo simples. DNA: moléculas em cada célula.");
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
  outra.bases = true;
  const rnam = { nome: "RNAm", celulas: lidos, bases: true };
  const proteina = { nome: "aminoácido", celulas: aminos, redondo: true };
  return fita === "rnam" ? [rnam, outra, proteina] : [outra, rnam, proteina];
}

const MAXIMO_DE_CODONS = 18;

// linhas: [{ nome, celulas, fortes, redondo, bases, trocadas }]. Sequências longas continuam no bloco de baixo.
// Com bases, cada letra do códon tem o seu quadrinho, na cor da base. Com trocadas, só as bases que mudaram têm cor.
function tiras(linhas, descricao, ...legenda) {
  const L = largura();
  const [margem, nomes, coluna, alto] = telaEstreita() ? [6, 88, 62, 32] : [12, 96, 60, 32];
  const porBloco = Math.floor((L - 2 * margem - nomes) / coluna);
  const total = Math.max(...linhas.map((l) => l.celulas.length));
  const n = Math.min(total, MAXIMO_DE_CODONS);
  const altoDoBloco = linhas.length * alto + 18;
  const blocos = Math.ceil(n / porBloco);
  const partes = Array.from({ length: blocos }, (_, b) => linhas.flatMap(({ nome, celulas, fortes = [], redondo, bases, trocadas }, k) => {
    const y = 14 + b * altoDoBloco + k * alto;
    return [escrever(margem, y + 20, nome, "start"), ...celulas.slice(b * porBloco, Math.min(n, (b + 1) * porBloco)).flatMap((texto, i) => {
      if (!texto) return [];
      const x = margem + nomes + i * coluna;
      if (bases) {
        const lado = (coluna - 6) / 3;
        const trocada = (j) => trocadas?.[b * porBloco + i][j];
        const quadrinhos = [...texto].map((base, j) => svg("rect", { x: x + 3 + j * lado, y: y + 1, width: lado, height: alto - 4, class: `base${trocada(j) ? " trocada" : ""} cor-${trocadas && !trocada(j) ? SEM_COR : DA_BASE[base]}` }));
        // As de borda grossa ficam por cima das vizinhas.
        return [...quadrinhos.filter((_, j) => !trocada(j)), ...quadrinhos.filter((_, j) => trocada(j)), ...[...texto].map((base, j) => escrever(x + 3 + (j + 0.5) * lado, y + 20, base, "middle", "na-celula"))];
      }
      return [svg("rect", { x: x + 1, y: y + 1, width: coluna - 2, height: alto - 4, rx: redondo ? 13 : 2, class: fortes[b * porBloco + i] ? "celula-de-codon destacada" : "celula-de-codon" }), escrever(x + coluna / 2, y + 20, texto, "middle", "na-celula")];
    })];
  })).flat();
  return figura(quadro(L, 14 + blocos * altoDoBloco, `${descricao}. ${linhas.map((l) => `${l.nome}: ${l.celulas.slice(0, n).filter(Boolean).join(" ")}`).join("; ")}.`, ...partes),
    ...legenda, ...(total > n ? [`O desenho mostra só os ${n} primeiros códons, de ${total}.`] : []));
}

const desenharSintese = (corpo, valores) => tiras(codonsAlinhados(corpo, valores), "Códons alinhados", "Cada coluna é um códon. " + (corpo.fita === "rnam"
  ? "O RNAm está no sentido 5' → 3', e os anticódons do RNAt, no 3' → 5'."
  : "A fita molde está no sentido 3' → 5', e o RNAm, no 5' → 3'."),
"Cada base tem sempre a mesma cor; o U, do RNA, usa a do T. Os pares são A com T ou U, e C com G.");

export function comparacaoDeCodons(corpo, { original, mutada }) {
  const limpar = (sequencia) => sequencia.replace(/[\s-]/g, "").toUpperCase().replaceAll("T", "U");
  const [toda, todaMutada] = [limpar(corpo.original), limpar(corpo.mutada)];
  const [antes, depois] = [trincas(toda).slice(0, original.length), trincas(todaMutada).slice(0, mutada.length)];
  const mudou = (a, b) => b.map((valor, i) => valor !== a[i]);
  // Compara com a outra sequência inteira: um códon que só deixou de ser lido, depois de uma parada, não mudou.
  const trocadas = (outra, codons) => codons.map((codon, i) => [...codon].map((base, j) => base !== outra[3 * i + j]));
  return [
    { nome: "original", celulas: antes, bases: true, trocadas: trocadas(todaMutada, antes) },
    { nome: "", celulas: original, redondo: true },
    { nome: "mutada", celulas: depois, fortes: mudou(antes, depois), bases: true, trocadas: trocadas(toda, depois) },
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
    return { nome: ciclo ? `ciclo ${ciclo}` : "início", valor, texto: contagem(valor), partes: ciclo ? [[valor / 2, 1], [valor / 2, 2]] : [[valor, 1]] };
  });
}

function desenharPcr(corpo) {
  const itens = ciclosDaPcr(corpo);
  return distribuicaoEmBarras(itens, "Moléculas de DNA em cada ciclo", "Em azul, a quantidade do ciclo anterior; em laranja, o que o ciclo acrescentou. Como as duas partes são iguais, cada barra tem o dobro da anterior.",
    ...(corpo.ciclos >= CICLOS_MOSTRADOS ? [`Aparecem só os ${CICLOS_MOSTRADOS} últimos ciclos.`] : []));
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

// Só têm cor as bandas que explicam as do filho: as da mãe e as que precisam vir do pai.
const corDaBanda = (l, quem) => (l.paterna ? "barra destacada cor-2" : l.filho && l.mae && quem !== "pai" ? "barra cor-1" : "barra");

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
        ...(l.paterna ? [linha(`M${x(1) + meia + 5} ${y}H${x(2) - meia - 5}`, "traco escondido cor-2")] : []),
        ...(l.filho && l.mae ? [linha(`M${x(0) + meia + 5} ${y}H${x(1) - meia - 5}`, "traco escondido cor-1")] : []),
        ...colunas.flatMap(([, quem], c) => (l[quem] ? [banda(c, corDaBanda(l, quem))] : [])),
        ...(l.ausente ? [banda(2, "traco escondido cor-2")] : [])];
    }),
  ];
  const notas = valores.paternas.length ? ["Bandas do filho: em azul, as que a mãe também tem; em laranja e cheias, as que ela não tem e só podem vir do pai."] : ["Todas as bandas do filho, em azul, existem na mãe. Não há banda para comparar com o suposto pai."];
  if (valores.ausentes.length) notas.push("Contorno tracejado: banda que falta no suposto pai.");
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
    return [linha(`M${x(k) + (k ? 12 : 0)} ${y(de)}L${x(k + 1) - 12} ${y(no.y)}`, `traco cor-${no.alelo === no.alelo.toUpperCase() ? DOMINANTE : RECESSIVO}`), escrever(x(k + 1), y(no.y) + 5, no.alelo)];
  }));
  const fim = x(niveis.length);
  partes.push(svg("circle", { cx: x(0), cy: y((total - 1) / 2), r: 4, class: "ponto" }),
    ...gametas.flatMap((g, i) => [linha(`M${fim + 13} ${y(i)}H${fim + 27}`, "traco escondido"), escrever(fim + 33, y(i) + 5, g, "start", "gameta")]));
  return figura(quadro(L, A, `Gametas de ${separarGenes(genotipo).join("")}: ${gametas.join(", ")}.`, ...partes),
    `${legenda}: cada caminho, da esquerda para a direita, forma um gameta${total > 1 ? `, com chance de 1/${total}` : ""}. Em azul, os alelos dominantes; em laranja, os recessivos.`);
}

// Com gametas demais para a árvore: os alelos de cada gene, lado a lado, e a multiplicação das escolhas.
function desenharEscolhas(genotipo) {
  const genes = separarGenes(genotipo).map((par) => [...new Set(par)]);
  const total = genes.reduce((n, alelos) => n * alelos.length, 1);
  const L = largura();
  const passo = Math.min(48, (L - 16) / genes.length);
  const x = (i) => L / 2 + (i - (genes.length - 1) / 2) * passo;
  const partes = genes.flatMap((alelos, i) => [
    ...alelos.flatMap((alelo, k) => {
      const y = 14 + (alelos.length > 1 ? k : 0.5) * 34;
      return [svg("rect", { x: x(i) - 13, y, width: 26, height: 28, rx: 4, class: `barra cor-${alelo === alelo.toUpperCase() ? DOMINANTE : RECESSIVO}` }), escrever(x(i), y + 19, alelo, "middle", "na-celula")];
    }),
    escrever(x(i), 106, String(alelos.length)),
    ...(i ? [escrever(x(i) - passo / 2, 106, "·")] : []),
  ]);
  return figura(quadro(L, 144, `Alelos que ${genes.length} genes de ${genotipo} podem mandar para o gameta: ${genes.map((g) => g.join(" ou ")).join("; ")}. Total: ${total}.`, ...partes, escrever(L / 2, 132, `= ${total} tipos de gametas`, "middle", "gameta")),
    `Indivíduo ${genotipo}: o gameta recebe um alelo de cada coluna. Em azul, os dominantes; em laranja, os recessivos. Embaixo, quantas escolhas há em cada gene.`);
}

function desenharGametas({ genotipo, genotipo2 }) {
  const nomes = [genotipo, genotipo2].filter(Boolean).map((g) => separarGenes(g).join(""));
  const iguais = nomes.length === 2 && nomes[0] === nomes[1];
  const desenhos = (iguais ? [nomes[0]] : nomes).map((nome) => desenharArvore(nome, iguais ? `Os dois indivíduos, ${nome}` : `Indivíduo ${nome}`) ?? desenharEscolhas(nome));
  return criar("div", "", ...desenhos);
}

/* ---------- heredogramas ---------- */

// Círculo: mulher; quadrado: homem; losango: sexo não informado.
// estado: "cheio" (tem a característica), "meio" (portador), "ponto" (portadora de gene no X) ou undefined.
function pessoa(x, y, sexo, estado, r = 17) {
  const classe = estado === "cheio" ? `pessoa cheia cor-${AFETADO}` : "pessoa";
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
  if ([mae, pai].includes("afetado") || comAvos) notas.push("todo pintado, em vermelho: tem a doença (aa)");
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
    `${QUATRO}${pessoas.some((p) => p.estado === "cheio") ? "; pintado, em vermelho: tem a característica" : ""}${pessoas.some((p) => p.estado === "ponto") ? "; ponto no centro: portadora" : ""}.`);
}

function desenharInfluencia({ tipo, pai_afetado: afetado }, valores) {
  if (tipo === "influenciada") {
    return barrasDeChances({ filhas: valores.afetadas_entre_filhas, "filhos homens": valores.afetados_entre_filhos, "no total": valores.afetados_total },
      "Chance de ter a característica", "Chance de ter a característica em cada grupo. Os genótipos são os mesmos nos dois sexos; o que muda é a manifestação.", { cor: () => AFETADO });
  }
  const homem = { sexo: "homem", estado: afetado === "nao" ? undefined : "cheio" };
  const mulher = { sexo: "mulher" };
  return casalComFilhos({ pais: [mulher, homem], filhos: [mulher, mulher, homem, homem] }, (p) => (p.sexo === "homem" ? "XY" : "XX"),
    `Heredograma de herança no cromossomo Y. O pai ${homem.estado ? "e todos os filhos homens têm" : "e os filhos homens não têm"} a característica.`,
    `${QUATRO}${homem.estado ? "; pintado, em vermelho: tem a característica" : ""}. O Y do pai vai para todos os filhos homens.`);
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
    return distribuicaoEmBarras(chancesPorFilhos(corpo).map((valor, i) => ({ nome: String(i), valor, texto: `${curto(100 * valor)}%`, cor: AFETADO, forte: condicao === "ao_menos" ? i >= k : i === k })),
      `Chance de cada quantidade de filhos ${alvo}`, `À esquerda, quantos dos ${n} filhos são o caso pedido (${alvo}). ${condicao === "ao_menos" ? "As barras cheias respondem à pergunta: somadas, elas dão P." : "A barra cheia responde à pergunta."}`);
  }
  // Uma sequência de nascimentos: primeiro os k filhos pedidos, depois os outros.
  const L = largura();
  const porLinha = telaEstreita() ? 6 : 10;
  const [passo, alto] = [(L - 16) / porLinha, 100];
  const [letra, p] = comSexo ? ["s", chance / 2] : ["p", chance];
  const partes = Array.from({ length: n }, (_, i) => {
    const naLinha = Math.min(porLinha, n - Math.floor(i / porLinha) * porLinha);
    const [x, y] = [L / 2 + ((i % porLinha) - (naLinha - 1) / 2) * passo, 52 + Math.floor(i / porLinha) * alto];
    return svg("g", {}, escrever(x, y - 26, `${i + 1}º`), pessoa(x, y, i < k && comSexo ? { menina: "mulher", menino: "homem" }[sexo] : "outro", i < k ? "cheio" : undefined, 15), escrever(x, y + 36, i < k ? letra : "q"));
  });
  return figura(quadro(L, Math.ceil(n / porLinha) * alto + 6, `Sequência de ${n} filhos: ${k} ${alvo} e ${n - k} dos outros casos.`, ...partes),
    `Uma das ordens possíveis. ${k ? `Pintado, em vermelho: ${alvo}. ` : ""}Aqui, ${letra}\u00a0=\u00a0${curto(100 * p)}% e q\u00a0=\u00a0${curto(100 * (1 - p))}%: P é o produto de todas essas chances.`);
}

/* ---------- herança quantitativa ---------- */

function desenharQuantitativa({ calculo, alelos }, valores) {
  if (calculo === "cruzamento") {
    return barrasDeChances(valores.fenotipos, "Chance de cada quantidade de alelos aditivos", "Os filhos, agrupados pelo número de alelos aditivos.", { encurtar: (nome) => nome.match(/\d+ alelos?/)[0], cor: () => DOMINANTE });
  }
  return distribuicaoEmBarras(valores.classes.map((c) => ({ nome: `k = ${c.alelos}: ${curto(c.valor)}`, valor: emNumero(c.proporcao), texto: `${curto(100 * emNumero(c.proporcao))}%`, cor: DOMINANTE, forte: c.alelos === alelos })),
    "Distribuição dos fenótipos", `Cada linha é um fenótipo: o número de alelos aditivos (k) e o valor. As porcentagens são as dos filhos de dois heterozigotos para todos os genes.${alelos === undefined ? "" : " A barra cheia é o indivíduo pedido."}`);
}

/* ---------- ligação e mapa ---------- */

const parentaisDe = (arranjo) => (arranjo === "trans" ? ["Ab", "aB"] : ["AB", "ab"]);

// De qual cromossomo do genitor (1 ou 2) veio cada alelo do gameta. Nos recombinantes, um de cada.
export const origemDosAlelos = (gameta, arranjo) => [...gameta].map((alelo, k) => parentaisDe(arranjo).findIndex((p) => p[k] === alelo) + 1);

// Um cromossomo deitado, com dois genes. cores: a de cada metade; na troca de cor houve permutação.
function cromossomoComGenes(x, y, comprimento, alelos, cores) {
  const [meio, fim] = [x + comprimento / 2, x + comprimento];
  const lugares = [x + comprimento / 4, x + (3 * comprimento) / 4];
  const pedacos = cores[0] === cores[1] ? [svg("rect", { x, y: y - 6, width: comprimento, height: 12, rx: 6, class: `barra cor-${cores[0]}` })]
    : [svg("path", { d: `M${meio} ${y - 6}H${x + 6}a6 6 0 0 0 0 12H${meio}Z`, class: `barra cor-${cores[0]}` }), svg("path", { d: `M${meio} ${y - 6}H${fim - 6}a6 6 0 0 1 0 12H${meio}Z`, class: `barra cor-${cores[1]}` })];
  return [...pedacos, ...[...alelos].flatMap((a, k) => [linha(`M${lugares[k]} ${y - 6}V${y + 6}`), escrever(lugares[k], y - 12, a)])];
}

function desenharLigacao({ arranjo }, { gametas }) {
  const L = largura();
  const parentais = parentaisDe(arranjo);
  const recombinantes = Object.keys(gametas).filter((g) => !parentais.includes(g));
  const [comprimento, alto, titulo] = [92, 44, 34];
  const texto = (g) => `${curto(gametas[g])}%`;
  const inicio = 14 + comprimento + 22;
  const fim = L - 14 - Math.max(...Object.keys(gametas).map((g) => texto(g).length)) * 8.5 - 8;
  const maior = Math.max(...Object.values(gametas));
  let y = 0;
  const partes = [["Parentais, sem permutação", parentais], ["Recombinantes, com permutação", recombinantes]].flatMap(([nome, grupo]) => {
    y += titulo;
    const cabecalho = escrever(14, y - 10, nome, "start", "nome-da-etapa");
    return [cabecalho, ...grupo.flatMap((g) => {
      const centro = y + 28;
      const tamanho = ((fim - inicio) * gametas[g]) / maior;
      y += alto;
      return [...cromossomoComGenes(14, centro, comprimento, g, origemDosAlelos(g, arranjo)),
        svg("rect", { x: inicio, y: centro - 11, width: Math.max(tamanho, 1), height: 22, class: "barra" }), escrever(inicio + tamanho + 8, centro + 5, texto(g), "start")];
    })];
  });
  return figura(quadro(L, y + 12, `Gametas formados. Parentais: ${parentais.map((g) => `${g}, ${texto(g)}`).join("; ")}. Recombinantes: ${recombinantes.map((g) => `${g}, ${texto(g)}`).join("; ")}.`, ...partes),
    "Azul e laranja são os dois cromossomos homólogos do genitor. O gameta parental recebe um deles inteiro; o recombinante, um pedaço de cada.");
}

// O genitor, antes da conta: o par de homólogos com os alelos em cis ou em trans.
function cromossomosDoGenitor(arranjo) {
  const pares = parentaisDe(arranjo);
  return criar("figure", "grafico generico", quadro(300, 120, `Par de cromossomos homólogos ${pares.join(" e ")}.`, ...pares.flatMap((alelos, i) => cromossomoComGenes(40, 48 + i * 48, 220, alelos, [i + 1, i + 1]))),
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
    ...distancias.map((_, i) => svg("rect", { x: xs[i], y: y - 7, width: xs[i + 1] - xs[i], height: 14, class: `barra cor-${i + 1}` })),
    ...xs.flatMap((x, i) => [linha(`M${x} ${y - 7}V${y + 7}`), escrever(x, y - 16, ordem[i], "middle", "nome")]),
    ...distancias.flatMap((d, i) => [cota(xs[i], xs[i + 1], 118), escrever(dentro((xs[i] + xs[i + 1]) / 2, medida(d)), 142, medida(d))]),
  ];
  return figura(quadro(L, 158, `Mapa: ${ordem[0]}, ${medida(distancias[0])}, ${ordem[1]}, ${medida(distancias[1])}, ${ordem[2]}.`, ...partes),
    `A distância entre os genes das pontas é a soma do trecho azul, ${ordem[0]}-${ordem[1]}, com o laranja, ${ordem[1]}-${ordem[2]}.`,
    foraDeEscala ? "Desenho fora de escala: uma distância é muito menor que a outra." : "As distâncias estão em escala.");
}

/* ---------- Hardy-Weinberg ---------- */

function hardyWeinberg(_, { p, genotipos }) {
  const x = [-0.09, 1.09];
  const curva = (f) => [espalhar(0, 1, 100, (v) => [v, f(v)])];
  // Nesta ordem, as curvas recebem as cores 1, 2 e 3: dominante, recessivo e heterozigoto.
  return montar({
    x, y: [-0.13, 1.13],
    curvas: [{ nome: "AA = p²", trechos: curva((v) => v * v) }, { nome: "aa = q²", trechos: curva((v) => (1 - v) ** 2) }, { nome: "Aa = 2·p·q", trechos: curva((v) => 2 * v * (1 - v)) }],
    pontos: [ponto(p, genotipos.AA, "AA", "homozigotos dominantes"), ponto(p, genotipos.Aa, "Aa", "heterozigotos"), ponto(p, genotipos.aa, "aa", "homozigotos recessivos")],
    verticais: [{ em: p, nome: "p" }],
    nomesDosEixos: ["p", "frequência"],
    notas: ["Na linha tracejada, as três frequências somam 1."],
  });
}

/* ---------- ligação com graficos.js ---------- */

// Gráficos em um par de eixos: (corpo, valores, proporcao) => o objeto descrito em plano.js.
export const FUNCOES = { "hardy-weinberg": hardyWeinberg };

const CORES_DA_INTERACAO = {
  complementares: { dominante: "os dois genes com dominante", mistura: "os outros casos" },
  epistasia_recessiva: { dominante: "os dois genes com dominante", recessivo: "EPISTÁTICO, que esconde o outro gene", mistura: "um gene com dominante e o outro sem" },
  epistasia_dominante: { dominante: "EPISTÁTICO, que esconde o outro gene", recessivo: "nenhum dominante", mistura: "só o outro gene com dominante" },
  duplicados: { dominante: "ao menos um gene com dominante", recessivo: "nenhum dominante" },
};

// "aa__ (epistático)" vira "aa": as letras são as que o aluno digitou.
const alelosEpistaticos = (fenotipos) => Object.keys(fenotipos).find((nome) => nome.includes("epistático"))?.replace(/_.*/, "") ?? "";

const corDaPelagem = (nome) => ({ selvagem: DOMINANTE, albino: RECESSIVO })[semExplicacao(nome)] ?? SEM_COR;
const corDoSangue = (tipo) => (tipo.startsWith("AB") ? HETEROZIGOTO : tipo.startsWith("O") ? RECESSIVO : DOMINANTE);

const TIPOS_DE_HERANCA = {
  incompleta: "O heterozigoto tem fenótipo próprio, intermediário: por isso são até três fenótipos.",
  codominancia: "O heterozigoto mostra as duas características: por isso são até três fenótipos.",
  letal_dominante: "Chances entre os que sobrevivem: AA fica de fora.",
  letal_recessivo: "Chances entre os que sobrevivem: aa fica de fora. Os genótipos são diferentes, mas o fenótipo é um só, o dominante.",
};

// Desenhos próprios em SVG, abaixo do resultado: (corpo, valores) => figure.
export const DESENHOS = {
  "divisao-celular": desenharDivisao,
  chargaff: (_, { porcentagens, quantidades }) => barras(["A", "T", "C", "G"].map((b) => ({ nome: b, valor: porcentagens[b], texto: `${curto(porcentagens[b])}%${quantidades ? ` (${contagem(quantidades[b])})` : ""}`, cor: DA_BASE[b] })),
    "Porcentagem de cada base", `As bases que formam par têm barras iguais: A com T, e C com G.${quantidades ? " Entre parênteses, a quantidade de bases." : ""}`),
  "sintese-proteica": desenharSintese,
  pcr: desenharPcr,
  "teste-de-paternidade": desenharGel,
  gametas: desenharGametas,
  cruzamento: (_, { fenotipos }) => barrasDeChances(fenotipos, "Chance de cada fenótipo", "Chance de cada fenótipo nos filhos. O sinal _ vale por qualquer alelo: A_ é AA ou Aa." + explicarCores(fenotipos)),
  descendencia: desenharDescendencia,
  "aconselhamento-genetico": desenharAconselhamento,
  "dominancia-e-letais": ({ tipo }, { fenotipos, sobreviventes = fenotipos }) => barrasDeChances(sobreviventes, `Chance de cada ${tipo === "letal_recessivo" ? "genótipo" : "fenótipo"}`, TIPOS_DE_HERANCA[tipo] + explicarCores(sobreviventes, { dominante: "homozigoto dominante", recessivo: "homozigoto recessivo" }), { encurtar: semExplicacao }),
  "alelos-multiplos": (_, { fenotipos }) => barrasDeChances(fenotipos, "Chance de cada pelagem", "Chance de cada pelagem nos filhotes. O alelo da pelagem selvagem domina todos os outros, e o da albina é recessivo a todos." + explicarCores(fenotipos, { dominante: "selvagem", recessivo: "albino", mistura: "intermediárias na ordem de dominância" }, corDaPelagem), { encurtar: semExplicacao, cor: corDaPelagem }),
  "tipos-sanguineos": (_, { tipos }) => barrasDeChances(tipos, "Chance de cada tipo sanguíneo", "Chance de cada tipo sanguíneo em um filho do casal." + explicarCores(tipos, { dominante: "alelo dominante, Iᴬ ou Iᴮ", recessivo: "O, só com alelos recessivos (ii)", heterozigoto: "AB, com os dois dominantes" }, corDoSangue), { cor: corDoSangue }),
  "interacao-genica": ({ tipo }, { fenotipos }) => barrasDeChances(fenotipos, "Chance de cada fenótipo", "Chance de cada fenótipo nos filhos. O sinal _ vale por qualquer alelo." + explicarCores(fenotipos, CORES_DA_INTERACAO[tipo]).replace("EPISTÁTICO", alelosEpistaticos(fenotipos)), { encurtar: (nome) => semExplicacao(nome).replace("com ao menos um dominante", "com dominante") }),
  "heranca-quantitativa": desenharQuantitativa,
  "ligacao-genica": desenharLigacao,
  "mapa-genico": desenharMapa,
  "ligada-ao-sexo": desenharLigadaAoX,
  "influenciada-pelo-sexo": desenharInfluencia,
  "mutacao-genica": (corpo, valores) => tiras(comparacaoDeCodons(corpo, valores), "Comparação das sequências", "Cada coluna é um códon, com o aminoácido embaixo. As bases coloridas, de borda grossa, são as que ficaram diferentes naquela posição. O fundo cinza marca o aminoácido que mudou.",
    ...(valores.mutada.length < valores.original.length && valores.mutada.at(-1) === "parada" ? ["Na sequência mutada, a leitura termina antes, no códon de parada."] : [])),
};

// Desenhos com letras, mostrados antes da conta: (modo) => figure com a classe "grafico generico".
export const GENERICOS = { "ligacao-genica": cromossomosDoGenitor };
