// Contas dos gráficos de funções, sem tocar na página. O formato que cada uma devolve está em plano.js.
import { curto } from "./desenhos.js";
import { FUNCOES as FISICA } from "./graficos_fisica.js";
import { FUNCOES as GENETICA } from "./graficos_genetica.js";
import { FUNCOES as QUIMICA } from "./graficos_quimica.js";
import { constante, cortarReta, espalhar, janela, montar, plano, ponto, tracar } from "./plano.js";

// Em todos os gráficos de Matemática, verde é a resposta.
const resposta = (p) => ({ ...p, cor: 3 });

/* ---------- 1º grau e inequações ---------- */

function reta({ a, b }) {
  const f = (x) => a * x + b;
  const x = janela([0, -b / a], 0.35);
  const y = janela([f(x[0]), f(x[1]), 0], 0.05);
  const pontos = [resposta(ponto(-b / a, 0, "x", "solução")), ponto(0, b, "C", "corte no eixo y", true)];
  return montar({ x, y, pontos, notas: ["A solução é onde a reta y = a·x + b corta o eixo x."], curvas: [{ nome: "y = a·x + b", trechos: [[[x[0], f(x[0])], [x[1], f(x[1])]]] }] });
}

const TESTES = { maior: (v) => v > 0, maior_igual: (v) => v >= 0, menor: (v) => v < 0, menor_igual: (v) => v <= 0 };

function inequacao(f, raizes, sinal, x, y) {
  const serve = TESTES[sinal];
  const comIgual = sinal.endsWith("_igual");
  const limites = [x[0], ...raizes, x[1]];
  // Entre duas raízes, o sinal não muda: basta testar o meio.
  const solucao = limites.slice(1).map((fim, i) => [limites[i], fim]).filter(([p, q]) => serve(f((p + q) / 2)));
  const pontos = raizes.map((r, i) => resposta(ponto(r, 0, raizes.length > 1 ? `x${"₁₂"[i]}` : "x", comIgual ? "entra na solução" : "não entra na solução", !comIgual)));
  const nota = solucao.length ? "A parte grossa do eixo x é a solução." : comIgual && raizes.length ? "Só a raiz é solução." : "Nenhum x é solução.";
  return montar({ x, y, pontos, solucao, notas: [nota], curvas: [{ nome: "f(x)", trechos: tracar(f, x, y, [], raizes) }] });
}

function inequacaoPrimeiroGrau({ a, b, sinal }) {
  const { x, y } = reta({ a, b });
  return inequacao((v) => a * v + b, [-b / a], sinal, x, y);
}

function inequacaoSegundoGrau({ a, b, c, sinal }, { raizes }) {
  const f = (v) => (a * v + b) * v + c;
  const xv = -b / (2 * a);
  const meia = (Math.max(Math.abs(xv), ...raizes.map((r) => Math.abs(r - xv)), Math.sqrt(Math.abs(f(xv) / a))) || 2) * 1.35;
  const x = [xv - meia, xv + meia];
  return inequacao(f, raizes, sinal, x, janela([0, f(xv), f(x[0])], 0.1));
}

/* ---------- equações: onde as duas curvas se encontram ---------- */

function modular({ a, b, c }, { solucoes }) {
  const f = (v) => Math.abs(a * v + b);
  const vertice = -b / a;
  const x = janela([0, vertice, ...solucoes], 0.35);
  const y = janela([0, c, f(x[0]), f(x[1])], 0.08);
  const pontos = solucoes.map((s, i) => resposta(ponto(s, c, solucoes.length > 1 ? `x${"₁₂"[i]}` : "x", "solução")));
  return montar({ x, y, pontos, curvas: [{ nome: "y = |a·x + b|", trechos: tracar(f, x, y, [], [vertice]) }, constante(c, x, `y = ${curto(c)}`)],
    notas: [solucoes.length ? "As soluções ficam onde as duas linhas se encontram." : "As linhas não se encontram: não há solução."] });
}

function exponencial({ a = 1, b, c }, { x: solucao }) {
  const f = (v) => a * b ** v;
  // Quanto x precisa andar para a função dobrar ou cair à metade.
  const dobra = 1 / Math.abs(Math.log2(b));
  const x = janela([0, solucao], 0.35, 1.5 * dobra);
  const y = janela([0, a, c], 0.25);
  return montar({ x, y, pontos: [resposta(ponto(solucao, c, "S", "solução")), ponto(0, a, "C", "corte no eixo y", true)],
    curvas: [{ nome: "y = a·bˣ", trechos: tracar(f, x, y) }, constante(c, x, `y = ${curto(c)}`)],
    notas: ["A solução fica onde as duas linhas se encontram."] });
}

function logaritmo({ logaritmando, base = 10 }, { logaritmo: valor }) {
  const f = (v) => Math.log(v) / Math.log(base);
  const fim = Math.max(logaritmando, base, 1) * 1.25;
  const x = [-fim * 0.12, fim];
  const y = janela([0, valor, f(fim), -f(fim) * 0.6], 0.12);
  const pontos = [resposta(ponto(logaritmando, valor, "P", "o logaritmo pedido"))];
  // Com números grandes, x = 1 fica colado no eixo y.
  if (fim < 40) pontos.push(ponto(1, 0, "R", "raiz: o logaritmo de 1 é sempre 0", true));
  return montar({ x, y, pontos, curvas: [{ nome: "y = log x", trechos: tracar(f, [0, fim], y, [0]) }],
    notas: ["A curva se aproxima do eixo y sem tocar nele: só existe logaritmo de número positivo."] });
}

/* ---------- função racional ---------- */

function racional({ a, b, c, d, x: dado }, { proibido, assintota_horizontal: horizontal, zero }) {
  const f = (v) => (a * v + b) / (c * v + d);
  // O tamanho dos ramos: a função é h + k / (x - p).
  const ramo = Math.sqrt(Math.abs((b * c - a * d) / (c * c)));
  const pontos = [];
  if (zero !== null) pontos.push(resposta(ponto(zero, 0, "R", "zero da função")));
  if (d !== 0) pontos.push(ponto(0, b / d, "C", "corte no eixo y", true));
  if (dado !== undefined) pontos.push(ponto(dado, f(dado), "P", "ponto pedido"));
  const x = janela([0, proibido - 2.5 * ramo, proibido + 2.5 * ramo, ...pontos.map((p) => p.x)], 0.12);
  const y = janela([0, horizontal - 2.5 * ramo, horizontal + 2.5 * ramo, ...pontos.map((p) => p.y)], 0.08);
  return montar({ x, y, pontos, curvas: [{ nome: "f(x)", trechos: tracar(f, x, y, [proibido]) }],
    verticais: [{ em: proibido, cor: 2 }], horizontais: [{ em: horizontal, cor: 2 }],
    notas: [`As linhas tracejadas são as assíntotas: x = ${curto(proibido)} e y = ${curto(horizontal)}.`] });
}

/* ---------- polinômios ---------- */

const semZeros = (p) => { const i = p.findIndex((c) => c !== 0); return i < 0 ? [0] : p.slice(i); };
export const valorEm = (p, x) => p.reduce((soma, c) => soma * x + c, 0);
const derivada = (p) => p.slice(0, -1).map((c, i) => c * (p.length - 1 - i));

// Raízes reais, em ordem: entre dois pontos em que a derivada é zero, o polinômio cruza o eixo no máximo uma vez.
export function raizesReais(coeficientes) {
  const p = semZeros(coeficientes);
  if (p.length < 2) return [];
  if (p.length === 2) return [-p[1] / p[0]];
  const longe = 1 + Math.max(...p.slice(1).map((c) => Math.abs(c / p[0])));
  const paradas = raizesReais(derivada(p));
  const quaseZero = (x) => Math.abs(valorEm(p, x)) <= 1e-10 * p.reduce((soma, c) => soma * Math.abs(x) + Math.abs(c), 0);
  const raizes = paradas.filter(quaseZero);
  const limites = [-longe, ...paradas, longe];
  limites.slice(1).forEach((fim, i) => {
    let [a, b] = [limites[i], fim];
    if (quaseZero(a) || quaseZero(b) || valorEm(p, a) * valorEm(p, b) > 0) return;
    const sobe = valorEm(p, b) > 0;
    for (let k = 0; k < 200 && a < b; k++) {
      const meio = (a + b) / 2;
      if (meio === a || meio === b) break;
      if (valorEm(p, meio) > 0 === sobe) b = meio;
      else a = meio;
    }
    raizes.push((a + b) / 2);
  });
  return raizes.sort((a, b) => a - b);
}

// Janela que mostra as raízes e as voltas da curva; o eixo y só entra se não estiver longe demais.
function janelaDoPolinomio(p, outros = []) {
  const voltas = raizesReais(derivada(p));
  const notaveis = [...raizesReais(p), ...voltas, ...outros];
  const [a, b] = notaveis.length ? [Math.min(...notaveis), Math.max(...notaveis)] : [0, 0];
  const vao = b - a || Math.abs(a) || 1;
  if (Math.min(Math.abs(a), Math.abs(b)) <= 4 * vao) notaveis.push(0);
  const x = janela(notaveis, 0.25);
  const f = (v) => valorEm(p, v);
  const alturas = [0, ...voltas.map(f), ...outros.map(f), ...(x[0] < 0 && x[1] > 0 ? [f(0)] : [])];
  const [baixo, alto] = [Math.min(...alturas), Math.max(...alturas)];
  const pontas = [f(x[0]), f(x[1])];
  // As pontas crescem muito depressa: elas saem do quadro para as voltas continuarem visíveis.
  const sobra = alto - baixo || Infinity;
  const y = janela([Math.max(Math.min(baixo, ...pontas), baixo - sobra), Math.min(Math.max(alto, ...pontas), alto + sobra)], 0.08);
  return { x, y, f, voltas };
}

function raizesDoPolinomio({ coeficientes }, { raizes, completo }) {
  const p = semZeros(coeficientes);
  const { x, y, f, voltas } = janelaDoPolinomio(p);
  const VEZES = { 1: "raiz", 2: "raiz dupla", 3: "raiz tripla" };
  const pontos = [];
  raizes.forEach((r, i) => {
    if (raizes.findIndex((o) => Math.abs(o - r) < 1e-9) !== i) return;
    const vezes = raizes.filter((o) => Math.abs(o - r) < 1e-9).length;
    pontos.push(resposta(ponto(r, 0, `x${"₁₂₃₄₅₆₇₈"[i]}`, VEZES[vezes] ?? `raiz que se repete ${vezes} vezes`)));
  });
  const outras = completo ? [] : raizesReais(p).filter((r) => !raizes.some((o) => Math.abs(o - r) < 1e-6 * (1 + Math.abs(r))));
  const notas = [];
  if (outras.length) notas.push(`A curva ${raizes.length ? "também " : ""}encontra o eixo x em ${outras.map((r) => `x ≈ ${curto(r)}`).join(" e ")}: ${outras.length > 1 ? "são raízes não racionais" : "é uma raiz não racional"}.`);
  if (!raizes.length && !outras.length) notas.push("A curva não toca o eixo x: não há raízes reais.");
  return montar({ x, y, pontos, notas, curvas: [{ nome: "P(x)", trechos: tracar(f, x, y, [], voltas) }] });
}

function divisao({ dividendo, divisor }, { quociente }) {
  const [p, d] = [semZeros(dividendo), semZeros(divisor)];
  const raiz = d.length === 2 ? [-d[1] / d[0]] : [];
  const { x, y, f, voltas } = janelaDoPolinomio(p, raiz);
  const curva = (nome, q) => ({ nome, trechos: tracar((v) => valorEm(q, v), x, y) });
  const pontos = raiz.map((r) => ponto(r, f(r), "A", "na raiz do divisor, D(x) é igual ao resto"));
  return montar({ x, y, pontos, curvas: [{ nome: "D(x), o dividendo", trechos: tracar(f, x, y, [], voltas) }, curva("d(x), o divisor", d), curva("Q(x), o quociente", quociente)] });
}

/* ---------- seno e cosseno ---------- */

// k·π, com k escrito como fração quando for simples: 3π/2.
export function emPi(k) {
  if (Math.abs(k) < 1e-12) return "0";
  for (let q = 1; q <= 12; q++) {
    const n = Math.round(k * q);
    if (Math.abs(k * q - n) > 1e-9 * Math.max(1, Math.abs(k * q)) || !n) continue;
    return `${n < 0 ? "−" : ""}${Math.abs(n) === 1 ? "" : Math.abs(n)}π${q > 1 ? `/${q}` : ""}`;
  }
  return `${curto(k)}π`;
}

function trigonometrica({ funcao, a, b, c, d = 0 }, { periodo, minimo, maximo }) {
  const f = (v) => a + b * Math[funcao === "seno" ? "sin" : "cos"](c * v + d);
  const x = [-periodo * 1.1, periodo * 1.1];
  const y = janela([0, minimo, maximo], 0.15);
  const g = montar({ x, y, pontos: [ponto(0, f(0), "C", "corte no eixo y", true)], curvas: [{ nome: "f(x)", trechos: tracar(f, x, y) }],
    horizontais: [{ em: minimo, cor: 2 }, { em: maximo, cor: 2 }],
    notas: [`As linhas tracejadas são o mínimo, ${curto(minimo)}, e o máximo, ${curto(maximo)}.`, `A curva se repete a cada ${emPi(periodo / Math.PI)}.`] });
  g.marcasX = [-4, -3, -2, -1, 0, 1, 2, 3, 4].map((k) => (k * periodo) / 4);
  g.rotulosX = g.marcasX.map((v) => emPi(v / Math.PI));
  return g;
}

/* ---------- plano cartesiano: retas e circunferências ---------- */

// Ponto da reta mais perto de (x; y).
function pe([a, b, c], [x, y]) {
  const t = (a * x + b * y + c) / (a * a + b * b);
  return [x - a * t, y - b * t];
}

function segmentoAB({ xa, ya, xb, yb }, { ponto_medio: meio }, proporcao) {
  const [A, B] = [[xa, ya], [xb, yb]];
  const reta = [yb - ya, xa - xb, xb * ya - xa * yb];
  const inclinada = xa !== xb && ya !== yb;
  return plano([A, B], proporcao, (x, y) => ({
    curvas: [{ nome: "segmento AB", trechos: [[A, B]] }, { nome: "reta que passa por A e B", trechos: cortarReta(reta, x, y) }],
    pontos: [ponto(...A, "A", "ponto dado"), ponto(...B, "B", "ponto dado"), resposta(ponto(...meio, "M", "ponto médio", true))],
    auxiliares: inclinada ? [[A, [xb, ya]], [[xb, ya], B]] : [],
    notas: inclinada ? ["A distância é a hipotenusa do triângulo retângulo tracejado."] : [],
  }));
}

function pontoEReta({ a, b, c, x0, y0 }, { distancia }, proporcao) {
  const P = [x0, y0];
  const F = pe([a, b, c], P);
  const naReta = distancia < 1e-12;
  return plano([P, F], proporcao, (x, y) => ({
    curvas: [{ nome: "reta", trechos: cortarReta([a, b, c], x, y) }, ...(naReta ? [] : [{ nome: `distância d = ${curto(distancia)}`, trechos: [[P, F]] }])],
    pontos: naReta ? [ponto(...P, "P", "ponto dado, que está na reta")] : [ponto(...P, "P", "ponto dado"), ponto(...F, "F", "ponto da reta mais perto de P", true)],
    notas: naReta ? [] : ["A distância é medida na perpendicular, formando 90° com a reta."],
  }));
}

// Em 0,1·0,9 e 0,3·0,3, os produtos iguais diferem na 16ª casa.
const mesmoValor = (p, q) => Math.abs(p - q) <= 1e-9 * Math.max(Math.abs(p), Math.abs(q));

function duasRetas(r1, r2, encontro, nomes, proporcao, { papel, paralelas, iguais }) {
  // Os pontos mais perto da origem garantem que as duas retas apareçam no quadro.
  const pes = [r1, r2].map((r) => pe(r, [0, 0]));
  const mesmaReta = !encontro && mesmoValor(r1[0] * r2[2], r2[0] * r1[2]) && mesmoValor(r1[1] * r2[2], r2[1] * r1[2]);
  // Sem ponto de encontro, um trecho para cada lado deixa as retas no meio do quadro, e não no canto.
  const [a, b] = [r1[0], r1[1]].map((v) => v / Math.hypot(r1[0], r1[1]));
  const trecho = Math.max(...pes.map(([p, q]) => Math.hypot(p, q))) || 1;
  const lados = [-trecho, trecho].map((t) => [pes[0][0] - b * t, pes[0][1] + a * t]);
  return plano(encontro ? [encontro, ...pes] : [...pes, ...lados], proporcao, (x, y) => ({
    segundaPorCima: mesmaReta,
    curvas: [r1, r2].map((r, i) => ({ nome: nomes[i], trechos: cortarReta(r, x, y) })),
    pontos: encontro ? [resposta(ponto(...encontro, "P", papel))] : [],
    notas: encontro ? [] : [mesmaReta ? iguais : paralelas],
  }));
}

const posicaoDeRetas = (v, { ponto: encontro }, proporcao) =>
  duasRetas([v.a1, v.b1, v.c1], [v.a2, v.b2, v.c2], encontro, ["reta 1", "reta 2"], proporcao,
    { papel: "ponto de encontro", paralelas: "As retas são paralelas: nunca se cruzam.", iguais: "As duas equações são da mesma reta: uma está em cima da outra." });

// Só o sistema com duas incógnitas cabe no plano: cada equação é uma reta.
function sistemaLinear({ coeficientes, termos }, { solucao }, proporcao) {
  if (coeficientes.length !== 2 || coeficientes.some((linha) => linha.length !== 2 || linha.every((v) => v === 0))) return undefined;
  const [r1, r2] = coeficientes.map(([a, b], i) => [a, b, -termos[i]]);
  return duasRetas(r1, r2, solucao && Object.values(solucao), ["1ª equação", "2ª equação"], proporcao,
    { papel: "solução, o ponto que está nas duas retas", paralelas: "As retas são paralelas: não há solução.", iguais: "As duas equações são da mesma reta: há infinitas soluções." });
}

function retaPorPonto({ a, b, c, x0, y0 }, { paralela, perpendicular }, proporcao) {
  const P = [x0, y0];
  const F = pe([a, b, c], P);
  const naReta = Math.hypot(P[0] - F[0], P[1] - F[1]) < 1e-9 * (1 + Math.hypot(...P));
  return plano([P, F], proporcao, (x, y) => ({
    curvas: [{ nome: "reta dada", trechos: cortarReta([a, b, c], x, y) }, { nome: "perpendicular", trechos: cortarReta(perpendicular, x, y) },
      ...(naReta ? [] : [{ nome: "paralela", trechos: cortarReta(paralela, x, y) }])],
    pontos: [ponto(...P, "P", naReta ? "ponto dado, que está na reta" : "ponto dado")],
  }));
}

function circunferencia(_, { centro: [xc, yc], raio }, proporcao) {
  const em = (graus) => [xc + raio * Math.cos((graus * Math.PI) / 180), yc + raio * Math.sin((graus * Math.PI) / 180)];
  return plano([[xc - raio, yc - raio], [xc + raio, yc + raio]], proporcao, {
    curvas: [{ nome: "circunferência", trechos: [Array.from({ length: 121 }, (_, k) => em(k * 3))] }, { nome: `raio r = ${curto(raio)}`, trechos: [[[xc, yc], em(30)]] }],
    pontos: [ponto(xc, yc, "C", "centro")],
  });
}

/* ---------- cônicas ---------- */

function elipse({ a, b }, { c, focos_no_eixo: eixo }, proporcao) {
  const foco = (s) => (eixo === "x" ? [s * c, 0] : [0, s * c]);
  return plano([[-a, -b], [a, b]], proporcao, {
    curvas: [{ nome: "elipse", trechos: [espalhar(0, 2 * Math.PI, 160, (t) => [a * Math.cos(t), b * Math.sin(t)])] }],
    pontos: c ? [ponto(...foco(1), "F₁", "foco"), ponto(...foco(-1), "F₂", "foco")] : [ponto(0, 0, "F", "os dois focos, juntos no centro")],
    notas: c ? ["Somando as distâncias de qualquer ponto da curva até os dois focos, dá sempre o mesmo valor."] : ["Com a = b, a elipse é uma circunferência."],
  });
}

function hiperbole({ a, b }, { c, assintota }, proporcao) {
  const largo = Math.max(2 * a, 1.3 * c);
  const alto = Math.min(b * Math.sqrt((largo / a) ** 2 - 1), largo);
  return plano([[-largo, -alto], [largo, alto]], proporcao, (x, y) => {
    // Cada ramo vai até onde sai do quadro, por cima ou pelos lados.
    const fim = Math.min(y[1], b * Math.sqrt((x[1] / a) ** 2 - 1));
    const ramo = (s) => espalhar(-fim, fim, 120, (v) => [s * a * Math.sqrt(1 + (v / b) ** 2), v]);
    return {
      curvas: [{ nome: "hipérbole", trechos: [ramo(-1), ramo(1)] }],
      pontos: [ponto(c, 0, "F₁", "foco"), ponto(-c, 0, "F₂", "foco")],
      auxiliares: [...cortarReta([assintota, -1, 0], x, y), ...cortarReta([assintota, 1, 0], x, y)],
      notas: ["As linhas tracejadas são as assíntotas: a curva se aproxima delas sem tocar."],
    };
  });
}

function parabolaDeitada({ p }, { foco, diretriz }, proporcao) {
  return plano([[diretriz, -2 * Math.abs(p)], [2 * p, 2 * Math.abs(p)]], proporcao, (x, y) => {
    const fim = Math.min(y[1], Math.sqrt(2 * p * (p > 0 ? x[1] : x[0])));
    return {
      curvas: [{ nome: "parábola", trechos: [espalhar(-fim, fim, 160, (v) => [(v * v) / (2 * p), v])] }],
      pontos: [ponto(...foco, "F", "foco"), ponto(0, 0, "V", "vértice", true)],
      verticais: [{ em: diretriz }],
      notas: [`A linha tracejada é a diretriz, x = ${curto(diretriz)}. Cada ponto da curva está à mesma distância dela e do foco.`],
    };
  });
}

const CONICAS = { elipse, hiperbole, parabola: parabolaDeitada };

/* ---------- números complexos: a + b·i é o ponto (a; b) ---------- */

const COMPLEXOS = {
  soma: ["z + w", "A soma é a diagonal do paralelogramo tracejado."],
  subtracao: ["z - w", "O tracejado de w até z tem o mesmo tamanho e a mesma direção de z - w."],
  multiplicacao: ["z·w", "Na multiplicação, os módulos se multiplicam e os ângulos se somam."],
  divisao: ["z / w", "Na divisão, os módulos se dividem e os ângulos se subtraem."],
};

function operacaoComComplexos({ operacao, a, b, c, d }, { real, imaginaria }, proporcao) {
  const [z, w, r] = [[a, b], [c, d], [real, imaginaria]];
  const [nome, nota] = COMPLEXOS[operacao];
  const ate = (p) => [[[0, 0], p]];
  return plano([[0, 0], z, w, r], proporcao, {
    curvas: [{ nome, trechos: ate(r) }, { nome: "z", trechos: ate(z) }, { nome: "w", trechos: ate(w) }],
    pontos: [ponto(...r, nome, "resultado"), ponto(...z, "z", "primeiro número", true), ponto(...w, "w", "segundo número", true)],
    auxiliares: { soma: [[z, r], [w, r]], subtracao: [[w, z]] }[operacao] ?? [],
    nomesDosEixos: ["Re", "Im"],
    notas: [nota],
  });
}

function formaTrigonometrica({ a, b }, { modulo, argumento }, proporcao) {
  const raio = modulo * 0.3;
  const arco = espalhar(0, (argumento * Math.PI) / 180, 60, (t) => [raio * Math.cos(t), raio * Math.sin(t)]);
  return plano([[0, 0], [a, b], [-raio, -raio], [raio, raio]], proporcao, {
    curvas: [{ nome: `módulo |z| = ${curto(modulo)}`, trechos: [[[0, 0], [a, b]]] }, ...(argumento ? [{ nome: `ângulo θ = ${curto(argumento)}°`, trechos: [arco] }] : [])],
    pontos: [ponto(a, b, "z", "o número no plano")],
    auxiliares: a && b ? [[[a, 0], [a, b]], [[0, b], [a, b]]] : [],
    nomesDosEixos: ["Re", "Im"],
    textos: argumento ? [{ x: raio * 1.35 * Math.cos((argumento * Math.PI) / 360), y: raio * 1.35 * Math.sin((argumento * Math.PI) / 360), texto: "θ" }] : [],
    notas: [argumento ? "O ângulo começa no eixo real positivo e gira no sentido anti-horário." : "z está no eixo real positivo, por isso θ = 0°."],
  });
}

const FUNCOES = {
  ...FISICA,
  ...QUIMICA,
  ...GENETICA,
  conicas: (corpo, valores, proporcao) => CONICAS[corpo.curva](corpo, valores, proporcao),
  "numeros-complexos": operacaoComComplexos,
  "forma-trigonometrica": formaTrigonometrica,
  "geometria-analitica": segmentoAB,
  "distancia-ponto-reta": pontoEReta,
  "posicao-de-retas": posicaoDeRetas,
  "reta-por-um-ponto": retaPorPonto,
  circunferencia,
  "sistema-linear": sistemaLinear,
  "primeiro-grau": reta,
  "inequacao-primeiro-grau": inequacaoPrimeiroGrau,
  "inequacao-segundo-grau": inequacaoSegundoGrau,
  "equacao-modular": modular,
  exponencial,
  logaritmo,
  "funcao-racional": racional,
  "divisao-de-polinomios": divisao,
  "raizes-de-polinomio": raizesDoPolinomio,
  "funcao-trigonometrica": trigonometrica,
};
export const ROTAS_DE_FUNCOES = Object.keys(FUNCOES);
// Devolve undefined quando não há o que desenhar no plano, como em um sistema com três incógnitas.
export const funcao = (rota, corpo, valores, proporcao = 1.6) => FUNCOES[rota](corpo, valores, proporcao);
