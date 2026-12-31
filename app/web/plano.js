// Peças comuns das contas de gráficos, sem tocar na página. Cada gráfico é um objeto que graficos.js desenha:
//   x, y          janela do gráfico
//   curvas        [{ nome, trechos: [[[x, y], …], …], cor }]; a primeira é a principal; cor (1 a 5) é opcional
//   pontos        [{ x, y, nome, papeis, vazado, cor }]
//   verticais, horizontais   retas tracejadas: [{ em, nome }]
//   solucao       trechos do eixo x que resolvem a inequação: [[início, fim], …]
//   auxiliares    segmentos tracejados finos: [[[x, y], [x, y]], …]
//   textos        [{ x, y, texto }]
//   nomesDosEixos ["Re", "Im"], no plano dos complexos
//   notas         frases da legenda
import { marcas } from "./desenhos.js";

const DIVISOES = 400;

// Janela com uma folga em volta dos valores que precisam aparecer.
export function janela(valores, folga = 0.25, minimo = 0) {
  const [a, b] = [Math.min(...valores), Math.max(...valores)];
  const sobra = Math.max((b - a) * folga, minimo) || Math.max(Math.abs(a) * 0.5, 1);
  return [a - sobra, b + sobra];
}

// Pontos da curva. Ela é cortada onde não existe (quebras) e onde sai muito da janela.
export function tracar(f, x, y, quebras = [], extras = []) {
  const altura = y[1] - y[0];
  const limite = [y[0] - altura, y[1] + altura];
  const passo = (x[1] - x[0]) / DIVISOES;
  const limites = [x[0], ...quebras.filter((q) => q > x[0] && q < x[1]), x[1]];
  return limites.slice(1).map((fim, i) => {
    const inicio = limites[i];
    // Perto de uma quebra a curva sobe ou desce sem parar: pontos cada vez mais próximos dela.
    const perto = (q, lado) => (quebras.includes(q) ? Array.from({ length: 30 }, (_, k) => q + lado * passo * 0.7 ** k) : [q]);
    const xs = [...perto(inicio, 1), ...perto(fim, -1), ...extras, ...Array.from({ length: DIVISOES }, (_, k) => x[0] + k * passo)]
      .filter((v) => v >= inicio && v <= fim).sort((p, q) => p - q);
    return xs.map((v) => [v, f(v)]).filter(([, v]) => !Number.isNaN(v)).map(([p, v]) => [p, Math.min(limite[1], Math.max(limite[0], v))]);
  }).filter((t) => t.length > 1);
}

// Pontos no mesmo lugar viram um só, com os dois papéis.
function juntar(pontos, x, y) {
  const lista = [];
  for (const p of pontos) {
    const igual = lista.find((o) => Math.abs(o.x - p.x) < (x[1] - x[0]) * 1e-6 && Math.abs(o.y - p.y) < (y[1] - y[0]) * 1e-6);
    if (igual) igual.papeis.push(...p.papeis);
    else lista.push({ ...p, papeis: [...p.papeis] });
  }
  return lista;
}

export function montar({ x, y, curvas, pontos = [], ...resto }) {
  return { x, y, curvas, pontos: juntar(pontos, x, y), marcasX: marcas(...x), marcasY: marcas(...y, 5), verticais: [], horizontais: [], auxiliares: [], notas: [], ...resto };
}

export const ponto = (x, y, nome, papel, vazado = false) => ({ x, y, nome, papeis: [papel], vazado });

export const constante = (c, x, nome) => ({ nome, trechos: [[[x[0], c], [x[1], c]]] });

// Janela com a mesma escala nos dois eixos: só assim 90° parece 90° e a circunferência não vira elipse.
// proporcao: largura do quadro dividida pela altura.
export function plano(lugares, proporcao, resto) {
  const faixa = (i, extra = []) => { const v = [...lugares.map((p) => p[i]), ...extra]; return [Math.min(...v), Math.max(...v)]; };
  let [fx, fy] = [faixa(0), faixa(1)];
  // Pontos que deveriam ser o mesmo podem diferir na 16ª casa. Sem isto, a janela teria largura quase zero.
  const bruto = Math.max(fx[1] - fx[0], fy[1] - fy[0]);
  const daOrigem = Math.max(...fx.map(Math.abs), ...fy.map(Math.abs));
  const vao = bruto > daOrigem * 1e-9 ? bruto : Math.max(daOrigem, 1);
  const longe = ([a, b]) => (a > 0 ? a : b < 0 ? -b : 0);
  // A origem entra no quadro, a não ser que esteja muito longe do desenho.
  if (Math.max(longe(fx), longe(fy)) <= 3 * vao) [fx, fy] = [faixa(0, [0]), faixa(1, [0])];
  const altura = Math.max(fy[1] - fy[0], (fx[1] - fx[0]) / proporcao, vao / 2) * 1.35;
  const centrar = ([a, b], tamanho) => [(a + b - tamanho) / 2, (a + b + tamanho) / 2];
  const [x, y] = [centrar(fx, altura * proporcao), centrar(fy, altura)];
  const dados = typeof resto === "function" ? resto(x, y) : resto;
  const g = montar({ x, y, ...dados });
  g.marcasX = marcas(...x, 10);
  const passo = g.marcasX.length > 1 ? g.marcasX[1] - g.marcasX[0] : 0;
  if (passo) g.marcasY = Array.from({ length: Math.floor(y[1] / passo) - Math.ceil(y[0] / passo) + 1 }, (_, k) => (Math.ceil(y[0] / passo) + k) * passo);
  return g;
}

// Pedaço da reta a·x + b·y + c = 0 que aparece na janela.
export function cortarReta([a, b, c], x, y) {
  const encontros = [];
  if (b) for (const v of x) encontros.push([v, -(a * v + c) / b]);
  if (a) for (const v of y) encontros.push([-(b * v + c) / a, v]);
  const folga = (x[1] - x[0]) * 1e-9;
  const dentro = encontros.filter(([p, q]) => p >= x[0] - folga && p <= x[1] + folga && q >= y[0] - folga && q <= y[1] + folga)
    .sort((p, q) => p[0] - q[0] || p[1] - q[1]);
  return dentro.length > 1 ? [[dentro[0], dentro.at(-1)]] : [];
}

export const espalhar = (de, ate, n, f) => Array.from({ length: n + 1 }, (_, k) => f(de + ((ate - de) * k) / n));
