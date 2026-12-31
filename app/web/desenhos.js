// Contas dos gráficos, sem tocar na página: onde fica cada ponto, linha e texto.
// O desenho em SVG é feito por graficos.js.

import { arredondar } from "./arredondar.js";

const EXPOENTES = "⁰¹²³⁴⁵⁶⁷⁸⁹";
const elevado = (n) => String(n).replace("-", "⁻").replace(/\d/g, (d) => EXPOENTES[d]);

// Número curto, no padrão brasileiro: até 6 algarismos, como nas respostas da API.
export function rotular(valor) {
  const n = Number(valor.toPrecision(6));
  if (n === 0) return "0";
  // Inteiros não perdem algarismos: 1234567 não vira 1234570.
  if (Number.isInteger(valor) && Math.abs(valor) < 1e12 && n !== valor) return String(valor).replace("-", "−");
  if (Math.abs(n) >= 1e9 || Math.abs(n) < 1e-4) {
    const [mantissa, expoente] = n.toExponential().split("e");
    return `${mantissa.replace(".", ",").replace("-", "−")}·10${elevado(Number(expoente))}`;
  }
  return String(n).replace(".", ",").replace("-", "−");
}

// Nos desenhos, até 2 casas decimais, como nos resultados.
export const curto = (valor) => arredondar(rotular(valor)).texto;

/* ---------- 2º grau ---------- */

// Passo "redondo" (1, 2 ou 5 vezes uma potência de 10) para cerca de n marcas no eixo.
export function marcas(inicio, fim, n = 6) {
  const bruto = (fim - inicio) / n;
  const potencia = 10 ** Math.floor(Math.log10(bruto));
  const passo = potencia * [1, 2, 5, 10].find((m) => m * potencia >= bruto * 0.999);
  const lista = [];
  // Com um intervalo menor que a precisão dos números, k * passo não avançaria e o laço não teria fim.
  if (!(passo > Math.max(Math.abs(inicio), Math.abs(fim)) * 1e-12)) return lista;
  for (let k = Math.ceil(inicio / passo); k * passo <= fim; k++) lista.push(k * passo);
  return lista;
}

export function parabola({ a, b, c }, { raizes, vertice: [xv, yv] }) {
  const f = (x) => (a * x + b) * x + c;
  // A janela é simétrica em torno do vértice e sempre mostra o eixo y, as raízes e um pouco dos braços.
  const alcance = Math.max(Math.abs(xv), ...raizes.map((r) => Math.abs(r - xv)), Math.sqrt(Math.abs(yv / a)));
  const meia = (alcance || 2) * 1.35;
  const x = [xv - meia, xv + meia];
  const alturas = [0, yv, f(x[0])];
  const folga = (Math.max(...alturas) - Math.min(...alturas)) * 0.1;
  const y = [Math.min(...alturas) - folga, Math.max(...alturas) + folga];

  const pontos = raizes.map((r, i) => ({ x: r, y: 0, tipo: "raiz", nome: raizes.length > 1 ? `x${"₁₂"[i]}` : "x" }));
  // Com Δ = 0, a raiz e o vértice são o mesmo ponto.
  if (raizes.length === 1) pontos[0] = { ...pontos[0], tipo: "vertice", nome: "V", tambem: "raiz" };
  else pontos.push({ x: xv, y: yv, tipo: "vertice", nome: "V" });
  const noEixo = pontos.find((p) => Math.abs(p.x) < meia * 1e-6);
  if (noEixo) noEixo.corte = true;
  else pontos.push({ x: 0, y: c, tipo: "corte", nome: "C", corte: true });

  // Toda parábola é exatamente uma curva de Bézier de 2º grau: bastam as pontas e o encontro das tangentes.
  const controle = [xv, f(x[0]) + (2 * a * x[0] + b) * (xv - x[0])];
  return { x, y, curva: [[x[0], f(x[0])], controle, [x[1], f(x[1])]], pontos, marcasX: marcas(...x), marcasY: marcas(...y, 5) };
}

/* ---------- estatística ---------- */

// linhas: [valor, frequência], em ordem crescente. Os valores ficam na distância real, para a média cair no lugar certo.
export function graficoDeLinhas(linhas, media) {
  const xs = linhas.map(([x]) => x);
  const total = xs.at(-1) - xs[0];
  const vaos = xs.slice(1).map((x, i) => x - xs[i]);
  const menorVao = vaos.length ? Math.min(...vaos) : 1;
  // Com um valor muito distante dos outros, os pontos se juntariam: eles passam a ter espaços iguais, e a média não é marcada.
  const emEscala = !total || total / menorVao <= 40;
  const posicoes = emEscala ? xs : xs.map((_, i) => i);
  const vao = emEscala ? menorVao : 1;
  const x = [posicoes[0] - vao * 0.8, posicoes.at(-1) + vao * 0.8];
  const topo = Math.max(...linhas.map(([, f]) => f));
  const inteiras = linhas.every(([, f]) => Number.isInteger(f));
  return {
    x, y: [0, topo * 1.12], media: emEscala ? media : undefined,
    pontos: linhas.map(([valor, f], i) => ({ x: posicoes[i], altura: f, nome: curto(valor) })),
    marcas: marcas(0, topo, 5).filter((m) => m > 0 && (!inteiras || Number.isInteger(m))),
  };
}

/* ---------- conjuntos ---------- */

const circulo = (x, y, r) => ({ x, y, rx: r, ry: r, giro: 0 });
const lugar = (x, y, largura, linhas) => ({ x, y, largura, linhas });

// Formas e lugar do texto em cada região. "AB" é o que está em A e B e em mais nenhum.
// Com quatro círculos faltariam regiões; quatro elipses formam todas as 15.
const DIAGRAMAS = {
  2: {
    tamanho: [480, 310],
    formas: { A: circulo(165, 170, 130), B: circulo(315, 170, 130) },
    nomes: { A: [95, 28], B: [385, 28] },
    lugares: { A: lugar(102, 170, 118, 7), AB: lugar(240, 170, 88, 7), B: lugar(378, 170, 118, 7) },
  },
  3: {
    tamanho: [480, 440],
    formas: { A: circulo(172, 170, 130), B: circulo(308, 170, 130), C: circulo(240, 288, 130) },
    nomes: { A: [90, 32], B: [390, 32], C: [392, 392] },
    lugares: {
      A: lugar(108, 138, 100, 4), B: lugar(372, 138, 100, 4), C: lugar(240, 362, 120, 4),
      AB: lugar(240, 112, 72, 3), AC: lugar(154, 258, 66, 3), BC: lugar(326, 258, 66, 3), ABC: lugar(240, 210, 84, 3),
    },
  },
  4: {
    tamanho: [560, 440],
    formas: {
      A: { x: 196, y: 254, rx: 202, ry: 118, giro: 45 }, B: { x: 252, y: 204, rx: 202, ry: 118, giro: 45 },
      C: { x: 308, y: 204, rx: 202, ry: 118, giro: -45 }, D: { x: 364, y: 254, rx: 202, ry: 118, giro: -45 },
    },
    nomes: { A: [30, 110], B: [120, 36], C: [440, 36], D: [530, 110] },
    lugares: {
      A: lugar(100, 256, 64, 4), B: lugar(182, 78, 100, 3), C: lugar(378, 78, 100, 3), D: lugar(460, 256, 64, 4),
      AB: lugar(146, 130, 84, 2), BC: lugar(280, 118, 70, 2), CD: lugar(414, 130, 84, 2),
      AC: lugar(178, 326, 36, 2), BD: lugar(382, 326, 36, 2), AD: lugar(280, 382, 90, 2),
      ABC: lugar(228, 178, 62, 3), BCD: lugar(332, 178, 62, 3), ACD: lugar(222, 354, 30, 1), ABD: lugar(338, 354, 30, 1),
      ABCD: lugar(280, 290, 110, 4),
    },
  },
};

// {4, 5, 6}; com decimais, a vírgula já está ocupada: {0,5; 1}.
export function escreverConjunto(elementos) {
  if (!elementos.length) return "∅";
  const escritos = elementos.map(rotular);
  return `{${escritos.join(escritos.some((e) => e.includes(",")) ? "; " : ", ")}}`;
}

export const diagrama = (quantos) => DIAGRAMAS[quantos];

// Em quais conjuntos está um ponto do desenho. Usada nos testes, para conferir cada região.
export function conjuntosDoPonto(formas, x, y) {
  return Object.entries(formas).filter(([, f]) => {
    const g = (f.giro * Math.PI) / 180;
    const [dx, dy] = [x - f.x, y - f.y];
    return ((dx * Math.cos(g) + dy * Math.sin(g)) / f.rx) ** 2 + ((-dx * Math.sin(g) + dy * Math.cos(g)) / f.ry) ** 2 < 1;
  }).map(([nome]) => nome).join("");
}

// Espaços que o SVG não junta em um só.
const ESPACO = "\u00a0".repeat(3);

// Distribui os textos em linhas que cabem na região. O que não couber vira "+ 5".
export function distribuir(textos, largura, maximo, porLetra = 9) {
  const caber = (lista, resto) => {
    const linhas = [];
    for (const texto of [...lista, ...(resto ? [`+ ${resto}`] : [])]) {
      const junto = linhas.length ? `${linhas.at(-1)}${ESPACO}${texto}` : texto;
      if (linhas.length && junto.length * porLetra <= largura && !texto.startsWith("+")) linhas[linhas.length - 1] = junto;
      else linhas.push(texto);
    }
    return linhas;
  };
  for (let quantos = textos.length; quantos >= 0; quantos--) {
    const linhas = caber(textos.slice(0, quantos), textos.length - quantos);
    if (linhas.length <= maximo) return linhas;
  }
  return [];
}

/* ---------- figuras ---------- */

const DESPROPORCAO = 5;

// Medidas muito diferentes virariam um risco: a menor é aumentada só no desenho.
function proporcionar(...medidas) {
  const minima = Math.max(...medidas) / DESPROPORCAO;
  return [medidas.map((m) => Math.max(m, minima)), medidas.some((m) => m < minima)];
}

const linha = (de, ate, tracejada = false) => ({ tipo: "linha", pontos: [de, ate], tracejada });
const poligono = (...pontos) => ({ tipo: "poligono", pontos });
// Cada medida tem a sua cor, repetida em tudo o que se refere a ela. Nas figuras: 1 é a base (ou o lado, ou o raio),
// 2 é a altura (ou a diagonal menor) e 3 é a terceira medida. As cores estão em estilo.css.
const pintar = (cor, parte) => ({ ...parte, cor });
// parte: "toda", "frente" (metade de baixo) ou "tras" (metade de cima, tracejada).
const elipse = (x, y, rx, ry, parte = "toda") => ({ tipo: "elipse", x, y, rx, ry, parte, tracejada: parte === "tras" });
// lado: para onde o texto se afasta do ponto.
const texto = (nome, valor, x, y, lado) => ({ tipo: "texto", texto: `${nome} ${curto(valor)}`, x, y, lado });
const meio = ([xa, ya], [xb, yb]) => [(xa + xb) / 2, (ya + yb) / 2];

const ACHATAR = 0.28; // quanto o círculo da base parece achatado
const FUNDO = 0.45; // quanto a profundidade encurta, na diagonal

// Quadradinho do ângulo reto no ponto p, entre as direções u e v (vetores unitários).
const anguloReto = ([x, y], u, v, t) => ({
  tipo: "linha", pontos: [[x + u[0] * t, y + u[1] * t], [x + (u[0] + v[0]) * t, y + (u[1] + v[1]) * t], [x + v[0] * t, y + v[1] * t]],
});
const sombra = (classe, ...pontos) => ({ tipo: "poligono", pontos, classe });
// "a = 5", ou só "a" no desenho genérico, que mostra as letras antes de qualquer conta.
const medida = (nome, valor, x, y, lado, sufixo = "") => ({ tipo: "texto", texto: valor === undefined ? nome : `${nome} = ${curto(valor)}${sufixo}`, x, y, lado });
// Arco do ângulo no vértice v, do lado que vai a p até o que vai a q, no sentido anti-horário.
function arco(v, p, q, r) {
  const graus = ([x, y]) => (Math.atan2(y - v[1], x - v[0]) * 180) / Math.PI;
  return { tipo: "setor", x: v[0], y: v[1], r, inicio: graus(p), angulo: (graus(q) - graus(p) + 360) % 360, marca: true };
}
const limitar = (valor, minimo, maximo) => Math.min(maximo, Math.max(minimo, valor));

const PLANAS = {
  // Hipotenusa embaixo, a à esquerda e b à direita. θ fica entre b e a hipotenusa, em frente ao cateto a.
  // Só o modo "metricas" mostra a altura e as projeções. "real" é a parte da hipotenusa que fica do lado de a.
  triangulo_retangulo({ a, b, h, angulo, altura, m, n, modo, real = 0.36 }) {
    const metricas = modo === "metricas";
    const parte = limitar(real, 0.12, 0.88);
    const alto = Math.sqrt(parte * (1 - parte));
    const topo = [parte, alto];
    const para = ([x, y]) => { const d = Math.hypot(x - parte, y - alto); return [(x - parte) / d, (y - alto) / d]; };
    const t = 0.045;
    const cota = metricas ? -0.13 : 0;
    const raio = 0.12;
    const metade = Math.atan2(alto, 1 - parte) / 2;
    const projecoes = metricas ? [linha(topo, [parte, 0], true), anguloReto([parte, 0], [-1, 0], [0, 1], t),
      ...[linha([0, cota], [1, cota]), linha([0, cota - 0.02], [0, cota + 0.02]), linha([1, cota - 0.02], [1, cota + 0.02])].map((l) => pintar(3, l)),
      medida("altura", altura, parte, alto * 0.35, parte < 0.5 ? "dentro_direita" : "dentro_esquerda"),
      medida("m", m, parte / 2, 0, "baixo"), medida("n", n, (1 + parte) / 2, 0, "baixo")] : [];
    const comAngulo = !metricas && modo !== "hipotenusa";
    // A projeção m tem a cor do cateto a, e n, a de b.
    const lados = [pintar(1, linha([0, 0], topo)), pintar(2, linha(topo, [1, 0])),
      ...(metricas ? [pintar(1, linha([0, 0], [parte, 0])), pintar(2, linha([parte, 0], [1, 0]))] : [pintar(3, linha([0, 0], [1, 0]))])];
    return [[poligono([0, 0], [1, 0], topo), anguloReto(topo, para([0, 0]), para([1, 0]), t), ...projecoes, ...lados,
      medida("a", a, parte / 2, alto / 2, "inclinado"), medida("b", b, (1 + parte) / 2, alto / 2, "inclinado_direita"),
      ...(comAngulo ? [arco([1, 0], topo, [0, 0], raio), medida("θ", angulo, 1 - raio * Math.cos(metade), raio * Math.sin(metade), "dentro_esquerda", "°")] : []),
      medida("h", h, 0.5, cota, "baixo")], parte !== real];
  },
  // Triângulo qualquer: cada ângulo no vértice em frente ao lado de mesma letra. Sem valores, é o desenho com as letras.
  triangulo_qualquer({ lados: [a, b, c] = [], angulos: [A, B, C] = [] }) {
    const [bb, cc, AA] = a ? [b, c, (A * Math.PI) / 180] : [0.75, 1, 1.0];
    const [vx, vy] = [bb * Math.cos(AA), bb * Math.sin(AA)];
    const largura = Math.max(cc, vx) - Math.min(0, vx);
    // Um triângulo quase achatado é esticado para cima só no desenho.
    const y = Math.max(vy, largura / DESPROPORCAO);
    const x = [Math.min(0, vx), Math.max(cc, vx)];
    const [pA, pB, pC] = [[0, 0], [cc, 0], [vx, y]];
    const r = Math.min(cc, Math.hypot(vx, y), Math.hypot(vx - cc, y)) * 0.18;
    // Cada lado tem a cor do ângulo em frente a ele, o de mesma letra.
    return [[poligono(pA, pB, pC), pintar(1, linha(pB, pC)), pintar(2, linha(pA, pC)), pintar(3, linha(pA, pB)),
      pintar(1, arco(pA, pB, pC, r)), pintar(2, arco(pB, pC, pA, r)), pintar(3, arco(pC, pA, pB, r)),
      medida("a", a, ...meio(pB, pC), vx > x[0] && vx < cc ? "inclinado_direita" : "direita"), medida("b", b, ...meio(pA, pC), "inclinado"), medida("c", c, cc / 2, 0, "baixo"),
      medida("A", A, 0, 0, "esquerda", "°"), medida("B", B, cc, 0, "direita", "°"), medida("C", C, vx, y, "cima", "°")], y !== vy];
  },
  // Três retas paralelas e duas transversais. A tracejada repete a segunda transversal a partir da primeira.
  tales({ a, b, c, d }) {
    const [[um, dois], fora] = [[a + b, c + d].map((v) => Math.max(v, Math.max(a + b, c + d) / 3)), Math.max(a + b, c + d) > 3 * Math.min(a + b, c + d)];
    const H = Math.min(um, dois) * 0.93;
    const [dx1, dx2] = [Math.sqrt(um * um - H * H), Math.sqrt(dois * dois - H * H)];
    const parte = limitar(a / (a + b), 0.2, 0.8);
    const y = H * (1 - parte);
    const g = H * 0.75;
    const [p, naS, naT] = [[0, H], [-dx1 * parte, y], [-dx1, 0]];
    const [q, qS, qT] = [[g, H], [g + dx2 * parte, y], [g + dx2, 0]];
    const [esq, dir] = [-dx1 - H * 0.22, g + dx2 + H * 0.22];
    const ponto = ([x, yy]) => ({ tipo: "ponto", x, y: yy });
    const reta = (nome, yy) => [linha([esq, yy], [dir, yy]), { tipo: "texto", texto: nome, x: dir, y: yy, lado: "direita" }];
    return [[sombra("sombra clara", p, naT, [dx2, 0]), sombra("sombra", p, naS, [dx2 * parte, y]), ...reta("r", H), ...reta("s", y), ...reta("t", 0),
      // Os segmentos entre as mesmas paralelas têm a mesma cor: a com c, e b com d.
      pintar(1, linha(p, naS)), pintar(2, linha(naS, naT)), pintar(1, linha(q, qS)), pintar(2, linha(qS, qT)), linha(p, [dx2, 0], true), ...[p, naS, naT, q, qS, qT].map(ponto),
      texto("a =", a, ...meio(p, naS), "inclinado"), texto("b =", b, ...meio(naS, naT), "inclinado"),
      texto("c =", c, ...meio(q, qS), "inclinado_direita"), texto("d =", d, ...meio(qS, qT), "inclinado_direita")], fora || parte !== a / (a + b), [
      `Hipótese: as retas r, s e t são paralelas. Conferindo: a / b = ${curto(a)} / ${curto(b)} = ${curto(a / b)} e c / d = ${curto(c)} / ${curto(d)} = ${curto(c / d)}. As razões são iguais`,
      "Por que funciona: a linha tracejada é paralela à segunda transversal e repete os segmentos c e d. Ela forma dois triângulos com os mesmos ângulos, o menor pintado e o maior até a reta t. Eles são semelhantes, e por isso os lados são proporcionais"]];
  },
  quadrado: ({ lado }) => [[poligono([0, 0], [1, 0], [1, 1], [0, 1]), pintar(1, linha([0, 0], [1, 0])), texto("lado", lado, 0.5, 0, "baixo")], false],
  retangulo({ base, altura }) {
    const [[b, h], fora] = proporcionar(base, altura);
    return [[poligono([0, 0], [b, 0], [b, h], [0, h]), pintar(1, linha([0, 0], [b, 0])), pintar(2, linha([b, 0], [b, h])), texto("base", base, b / 2, 0, "baixo"), texto("altura", altura, b, h / 2, "direita")], fora];
  },
  triangulo({ base, altura }) {
    const [[b, h], fora] = proporcionar(base, altura);
    return [[poligono([0, 0], [b, 0], [b / 2, h]), pintar(1, linha([0, 0], [b, 0])), pintar(2, linha([b / 2, 0], [b / 2, h], true)),
      texto("base", base, b / 2, 0, "baixo"), texto("altura", altura, b / 2, h * 0.4, "centro")], fora];
  },
  trapezio({ base, base_menor: menor, altura }) {
    const [[b, h], fora] = proporcionar(base, altura);
    const topo = (menor / base) * b;
    const x = (b - topo) / 2;
    return [[poligono([0, 0], [b, 0], [x + topo, h], [x, h]), pintar(1, linha([0, 0], [b, 0])), pintar(3, linha([x, h], [x + topo, h])), pintar(2, linha([b / 2, 0], [b / 2, h], true)),
      texto("base maior", base, b / 2, 0, "baixo"), texto("base menor", menor, b / 2, h, "cima"), texto("altura", altura, b / 2, h / 2, "centro")], fora];
  },
  losango({ diagonal_maior: maior, diagonal_menor: menor }) {
    const [[d, e], fora] = proporcionar(maior, menor);
    return [[poligono([0, 0], [d / 2, -e / 2], [d, 0], [d / 2, e / 2]), pintar(1, linha([0, 0], [d, 0], true)), pintar(2, linha([d / 2, -e / 2], [d / 2, e / 2], true)),
      texto("D =", maior, d, 0, "direita"), texto("d =", menor, d / 2, -e / 2, "baixo")], fora, "D: diagonal maior; d: diagonal menor"];
  },
  hexagono({ lado }) {
    const p = [0, 1, 2, 3, 4, 5].map((k) => [Math.cos((k * Math.PI) / 3), Math.sin((k * Math.PI) / 3)]);
    return [[poligono(...p), pintar(1, linha(p[4], p[5])), texto("lado", lado, 0, p[4][1], "baixo")], false];
  },
  // Com um lado embaixo. Acima de 60 lados, o desenho já não se distingue de um círculo.
  poligono({ n, lado }) {
    const lados = Math.min(n, 60);
    const giro = -Math.PI / 2 - Math.PI / lados;
    const p = Array.from({ length: lados }, (_, k) => [Math.cos(giro + (2 * k * Math.PI) / lados), Math.sin(giro + (2 * k * Math.PI) / lados)]);
    return [[poligono(...p), ...(lado === undefined ? [] : [pintar(1, linha(p[0], p[1])), texto("lado", lado, 0, p[0][1], "baixo")])], false];
  },
  // A fatia começa no raio da direita e abre no sentido anti-horário.
  setor({ raio, angulo }) {
    const metade = (angulo / 2) * (Math.PI / 180);
    // Em fatias finas, o ângulo não cabe dentro e vai para fora do arco.
    const dentro = angulo >= 35;
    const [x, y] = [Math.cos(metade), Math.sin(metade)].map((v) => v * (dentro ? 0.45 : 1.03));
    return [[elipse(0, 0, 1, 1), pintar(1, { tipo: "setor", x: 0, y: 0, r: 1, angulo }), pintar(2, linha([0, 0], [1, 0])), { tipo: "setor", x: 0, y: 0, r: 0.2, angulo, marca: true },
      { tipo: "ponto", x: 0, y: 0 }, texto("raio", raio, 0.55, 0, "baixo"),
      { tipo: "texto", texto: `${curto(angulo)}°`, x, y, lado: dentro ? "centro" : "direita" }], false];
  },
  circulo: ({ raio }) => [[elipse(0, 0, 1, 1), pintar(1, linha([0, 0], [1, 0], true)), { tipo: "ponto", x: 0, y: 0 }, texto("raio", raio, 0.5, 0, "cima")], false],
};

// Caixa em perspectiva: só o canto de trás, embaixo e à esquerda, fica escondido.
function caixa(c, l, h) {
  const [dx, dy] = [l * FUNDO, l * FUNDO];
  const fundo = ([x, y]) => [x + dx, y + dy];
  const [a, b, topoB, topoA] = [[0, 0], [c, 0], [c, h], [0, h]];
  return {
    linhas: [poligono(a, b, topoB, topoA), linha(b, fundo(b)), linha(topoB, fundo(topoB)), linha(topoA, fundo(topoA)),
      linha(fundo(b), fundo(topoB)), linha(fundo(topoB), fundo(topoA)),
      linha(a, fundo(a), true), linha(fundo(a), fundo(b), true), linha(fundo(a), fundo(topoA), true)],
    profundidade: meio(b, fundo(b)),
  };
}

// base: vértices em volta, com os escondidos marcados. As arestas que tocam um escondido ficam tracejadas.
function prisma(base, escondidos, h) {
  const n = base.length;
  const subir = ([x, y]) => [x, y + h];
  const atras = (i) => escondidos.includes(i % n);
  return [poligono(...base.map(subir)),
    ...base.map((p, i) => linha(p, base[(i + 1) % n], atras(i) || atras(i + 1))),
    ...base.map((p, i) => linha(p, subir(p), atras(i)))];
}

const redondo = (r, h) => [elipse(0, 0, r, r * ACHATAR, "frente"), elipse(0, 0, r, r * ACHATAR, "tras"),
  pintar(2, linha([0, 0], [0, h], true)), pintar(1, linha([0, 0], [r, 0], true))];

const ESPACIAIS = {
  cubo({ lado }) {
    return [[...caixa(1, 1, 1).linhas, pintar(1, linha([0, 0], [1, 0])), texto("aresta", lado, 0.5, 0, "baixo")], false];
  },
  paralelepipedo({ comprimento, largura, altura }) {
    const [[c, l, h], fora] = proporcionar(comprimento, largura, altura);
    const { linhas, profundidade } = caixa(c, l, h);
    return [[...linhas, pintar(1, linha([0, 0], [c, 0])), pintar(3, linha([c, 0], [c + l * FUNDO, l * FUNDO])), pintar(2, linha([0, 0], [0, h])), texto("comprimento", comprimento, c / 2, 0, "baixo"), texto("largura", largura, ...profundidade, "diagonal"),
      texto("altura", altura, 0, h / 2, "esquerda")], fora];
  },
  cilindro({ raio, altura }) {
    const [[d, h], fora] = proporcionar(2 * raio, altura);
    const r = d / 2;
    return [[...redondo(r, h), elipse(0, h, r, r * ACHATAR), linha([-r, 0], [-r, h]), linha([r, 0], [r, h]),
      texto("raio", raio, 0, -r * ACHATAR, "baixo"), texto("altura", altura, 0, h * 0.5, "centro")], fora];
  },
  cone({ raio, altura }) {
    const [[d, h], fora] = proporcionar(2 * raio, altura);
    const r = d / 2;
    return [[...redondo(r, h), linha([-r, 0], [0, h]), linha([r, 0], [0, h]),
      texto("raio", raio, 0, -r * ACHATAR, "baixo"), texto("altura", altura, 0, h * 0.4, "centro")], fora];
  },
  tronco_de_cone({ raio, raio_menor: menor, altura }) {
    const [[d, h], fora] = proporcionar(2 * raio, altura);
    const r = d / 2;
    const topo = Math.max((menor / raio) * r, r * 0.1);
    return [[...redondo(r, h), elipse(0, h, topo, topo * ACHATAR), pintar(3, linha([0, h], [topo, h], true)), linha([-r, 0], [-topo, h]), linha([r, 0], [topo, h]),
      texto("raio", raio, 0, -r * ACHATAR, "baixo"), texto("raio menor", menor, 0, h + topo * ACHATAR, "cima"),
      texto("altura", altura, 0, h * 0.45, "centro")], fora || menor / raio < 0.1];
  },
  esfera({ raio }) {
    return [[elipse(0, 0, 1, 1), elipse(0, 0, 1, ACHATAR, "frente"), elipse(0, 0, 1, ACHATAR, "tras"), pintar(1, linha([0, 0], [1, 0], true)),
      { tipo: "ponto", x: 0, y: 0 }, texto("raio", raio, 0.5, 0, "cima")], false];
  },
  piramide({ lado, altura }) {
    const [[l, h], fora] = proporcionar(lado, altura);
    const k = l * FUNDO;
    const [a, b, c, d] = [[0, 0], [l, 0], [l + k, k], [k, k]];
    const centro = meio(a, c);
    const ponta = [centro[0], centro[1] + h];
    return [[poligono(a, b, ponta), linha(b, c), linha(c, ponta), linha(a, d, true), linha(d, c, true), linha(d, ponta, true), pintar(1, linha(a, b)), pintar(2, linha(centro, ponta, true)),
      texto("lado da base", lado, l / 2, 0, "baixo"), texto("altura", altura, centro[0], centro[1] + h * 0.35, "centro")], fora];
  },
  prisma_triangular({ lado, altura }) {
    const [[l, h], fora] = proporcionar(lado, altura);
    const base = [[0, 0], [l, 0], [l * 0.6, l * 0.87 * FUNDO]];
    return [[...prisma(base, [2], h), pintar(1, linha(base[0], base[1])), pintar(2, linha(base[0], [0, h])), texto("lado da base", lado, l / 2, 0, "baixo"), texto("altura", altura, 0, h / 2, "esquerda")], fora];
  },
  prisma_hexagonal({ lado, altura }) {
    const [[d, h], fora] = proporcionar(2 * lado, altura);
    const base = [0, 1, 2, 3, 4, 5].map((k) => [(d / 2) * Math.cos((k * Math.PI) / 3), (d / 2) * Math.sin((k * Math.PI) / 3) * FUNDO]);
    return [[...prisma(base, [1, 2], h), pintar(1, linha(base[4], base[5])), pintar(2, linha(base[3], [base[3][0], base[3][1] + h])), texto("lado da base", lado, 0, base[4][1], "baixo"), texto("altura", altura, -d / 2, h / 2, "esquerda")], fora];
  },
};

// Devolve { partes, foraDeEscala, legenda }, com y para cima, ou undefined se a figura não tiver desenho.
export function figura(nome, medidas) {
  const montar = PLANAS[nome] ?? ESPACIAIS[nome];
  if (!montar) return undefined;
  const [partes, foraDeEscala, legenda] = montar(medidas);
  return { partes, foraDeEscala, legenda, plana: nome in PLANAS };
}

// Menor retângulo que contém o desenho, sem contar os textos.
export function limites(partes) {
  const xs = [];
  const ys = [];
  for (const p of partes) {
    if (p.pontos) p.pontos.forEach(([x, y]) => { xs.push(x); ys.push(y); });
    if (p.tipo === "elipse") { xs.push(p.x - p.rx, p.x + p.rx); ys.push(p.y - p.ry, p.y + p.ry); }
  }
  return { x: [Math.min(...xs), Math.max(...xs)], y: [Math.min(...ys), Math.max(...ys)] };
}
