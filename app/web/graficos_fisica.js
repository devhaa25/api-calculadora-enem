// Gráficos e desenhos de Física.
//
// Código de cores da matéria (as cores estão em estilo.css, nas classes cor-1 a cor-5):
//   azul (1)      o que se move: velocidade, deslocamento, energia cinética, corrente elétrica, ondas
//   laranja (2)   o que empurra: força aplicada ou resultante, tensão, energia potencial
//   verde (3)     aceleração, atrito e campo magnético
//   roxo (4)      peso e normal
//   vermelho (5)  quente e carga positiva, sempre em par com o azul: frio e carga negativa
// Com dois corpos, lados ou meios, a cor diz de quem é a medida: o 1º é azul, e o 2º, laranja. A soma dos dois é verde.
// Componentes e projeções têm a cor da grandeza, em tracejado.
// Chão, paredes, líquidos, eixos e cotas ficam sem cor. Vermelho não aparece com laranja nem com verde, e azul não aparece com
// roxo, porque se confundem: ao lado de cargas ou fontes coloridas, a força e o trabalho ficam na cor do texto.
// A cor nunca é a única pista: tudo o que é colorido tem o nome escrito ao lado, e as letras não são pintadas.
// Nos gráficos em eixos (FUNCOES), a força da mola, a energia elástica e a gravidade têm a cor da grandeza. Nos outros, a cor só separa as curvas (1ª azul, 2ª laranja),
// mas, quando elas são temperaturas, a mais fria vem primeiro, para ficar azul.
import { curto } from "./desenhos.js";
import { espalhar, janela, montar, plano, ponto, tracar } from "./plano.js";
import { barras, criar, quadro, svg, telaEstreita } from "./svg.js";

const [MOVIMENTO, CORRENTE, ONDA, CINETICA] = Array(4).fill("cor-1");
const [FORCA, TENSAO, POTENCIAL, DESTAQUE] = Array(4).fill("cor-2");
const [ACELERACAO, ATRITO, CAMPO] = Array(3).fill("cor-3");
const PESO = "cor-4";
const [QUENTE, FRIO] = ["cor-5", "cor-1"];
const [POSITIVA, NEGATIVA] = ["cor-5", "cor-1"];
const [PRIMEIRO, SEGUNDO, SOMA] = ["cor-1", "cor-2", "cor-3"];
const PAR = [PRIMEIRO, SEGUNDO];

const INDICES = "₀₁₂₃₄₅₆₇₈₉";
const indice = (n) => String(n).replace(/\d/g, (d) => INDICES[d]);
const radianos = (graus) => (graus * Math.PI) / 180;

/* ---------- gráficos em um par de eixos ---------- */

// Janela que sempre mostra o zero, com espaço para os números do eixo.
function comZero(...valores) {
  const [a, b] = [Math.min(0, ...valores), Math.max(0, ...valores)];
  const vao = b - a || 1;
  return [a - vao * 0.14, b + vao * 0.2];
}

const reta = (nome, ...pontos) => ({ nome, trechos: [pontos] });

// Uma grandeza y que depende de x, com o caso do aluno (A) e outro, para comparar (B).
function comparar({ f, x, fator, nome, eixos, papelA, papelB, nota, inicio = 0, cor }) {
  const outro = x * fator;
  if (![x, outro, f(x), f(outro)].every(Number.isFinite) || !f(x)) return undefined;
  const jx = comZero(x, outro);
  const jy = comZero(f(x) * (inicio ? 2 : 1), f(outro));
  return montar({
    x: jx, y: jy, curvas: [{ nome, cor, trechos: tracar((v) => (v > 0 || !inicio ? f(v) : NaN), [inicio * x, jx[1]], jy, [], [x, outro]) }],
    pontos: [ponto(x, f(x), "A", papelA), ponto(outro, f(outro), "B", papelB, true)],
    nomesDosEixos: eixos, notas: [nota],
  });
}

// Reta que passa pela origem: a tensão no resistor, a força da mola, a carga do capacitor.
function proporcional(x, y, nome, eixos, papel, nota, cor) {
  const [jx, jy] = [comZero(x * 1.3), comZero(y * 1.3)];
  return montar({ x: jx, y: jy, curvas: [{ ...reta(nome, [0, 0], [x * 1.35, y * 1.35]), cor }], pontos: [ponto(x, y, "A", papel)],
    auxiliares: [[[x, 0], [x, y]], [[0, y], [x, y]]], nomesDosEixos: eixos, notas: [nota] });
}

function encontro({ unidades = "m", s1 = 0, v1, s2, v2 }, { tempo, posicao }) {
  const [distancia, hora] = unidades === "km" ? ["km", "h"] : ["m", "s"];
  const fim = tempo * 1.3;
  return montar({
    x: comZero(fim), y: comZero(s1, s2, posicao, s1 + v1 * fim, s2 + v2 * fim),
    curvas: [reta("móvel 1", [0, s1], [fim, s1 + v1 * fim]), reta("móvel 2", [0, s2], [fim, s2 + v2 * fim])],
    pontos: [ponto(tempo, posicao, "E", "encontro")],
    auxiliares: [[[tempo, 0], [tempo, posicao]], [[0, posicao], [tempo, posicao]]],
    nomesDosEixos: [`t (${hora})`, `S (${distancia})`], notas: ["Os móveis se encontram onde as retas se cruzam."],
  });
}

function velocidadeNoTempo(_, { solucoes }) {
  if (!solucoes.every((s) => s.t > 0)) return undefined;
  const fim = Math.max(...solucoes.map((s) => s.t));
  const [s1, s2] = solucoes;
  // Com v₀ conhecida, as duas soluções estão na mesma reta.
  const mesmaReta = s2 && Math.abs(s1.v0 - s2.v0) <= 1e-9 * Math.abs(s1.v0);
  const papel = (texto, i) => (s2 ? `${texto} da ${i + 1}ª solução` : texto);
  const pontos = mesmaReta || !s2
    ? [["início", 0, s1.v0], ...solucoes.map((s, i) => [papel("final", i), s.t, s.v])]
    : solucoes.flatMap((s, i) => [[papel("início", i), 0, s.v0], [papel("final", i), s.t, s.v]]);
  const retas = mesmaReta || !s2 ? [reta("velocidade", [0, s1.v0], [fim, s1.v0 + s1.a * fim])]
    : solucoes.map((s, i) => reta(`${i + 1}ª solução`, [0, s.v0], [s.t, s.v]));
  const muda = solucoes.some((s) => s.v0 < 0 || s.v < 0);
  return montar({
    x: comZero(fim), y: comZero(...pontos.map((p) => p[2])), curvas: retas,
    pontos: pontos.map(([texto, t, v], i) => ponto(t, v, "ABCD"[i], texto)),
    auxiliares: solucoes.map((s) => [[s.t, 0], [s.t, s.v]]),
    nomesDosEixos: ["t (s)", "v (m/s)"],
    notas: [`A área entre a reta e o eixo t é o deslocamento, ${curto(s1.d)} m${muda ? ": abaixo do eixo, ela conta como negativa" : ""}.`],
  });
}

function trajetoria({ v0, angulo = 0, altura = 0, g = 10 }, { tempo, alcance, altura_maxima: maxima }, proporcao) {
  const seno = Math.sin(radianos(angulo));
  // Lançado para baixo, o corpo não sobe: a maior altura é a inicial.
  const subida = Math.max(0, (v0 * seno) / g);
  const eixos = ["x (m)", "y (m)"];
  if (Math.abs(angulo) === 90 || !v0) {
    const f = (t) => Math.max(0, altura + v0 * seno * t - (g * t * t) / 2);
    return montar({ x: comZero(tempo), y: comZero(maxima), curvas: [reta("altura", ...espalhar(0, tempo, 200, (t) => [t, f(t)]))],
      pontos: [ponto(0, altura, "L", "lançamento"), ponto(subida, maxima, "H", "altura máxima"), ponto(tempo, 0, "C", "chega ao chão")],
      nomesDosEixos: ["t (s)", "h (m)"], notas: [`O corpo ${subida ? "sobe e desce na mesma linha" : "desce em linha reta"}. O gráfico mostra a altura em cada instante.`] });
  }
  const vx = v0 * Math.cos(radianos(angulo));
  const lugar = (t) => [vx * t, Math.max(0, altura + v0 * seno * t - (g * t * t) / 2)];
  const dados = {
    curvas: [reta("trajetória", ...espalhar(0, tempo, 200, lugar))],
    pontos: [ponto(0, altura, "L", "lançamento"), ponto(vx * subida, maxima, "H", "altura máxima"), ponto(alcance, 0, "C", "chega ao chão")],
    nomesDosEixos: eixos,
  };
  // Trajetórias muito baixas ou muito estreitas não apareceriam com a mesma escala nos dois eixos.
  if (alcance / maxima < 12 && maxima / alcance < 12) return plano([[0, altura], [vx * subida, maxima], [alcance, 0]], proporcao, dados);
  return montar({ x: comZero(alcance), y: comZero(maxima), ...dados, notas: ["Os dois eixos têm escalas diferentes, para a curva aparecer: o ângulo do desenho não é o real."] });
}

function centroDeMassa({ massas, xs, ys }, { x, y = 0 }, proporcao) {
  if (massas.length > 8) return undefined;
  const corpos = massas.map((m, i) => [xs[i], ys?.[i] ?? 0, m]);
  return plano(corpos, proporcao, {
    curvas: [{ nome: "centro de massa", trechos: [] }],
    pontos: [...corpos.map(([a, b, m], i) => ponto(a, b, `m${indice(i + 1)}`, `massa ${curto(m)}`)), ponto(x, y, "CM", "centro de massa", true)],
    auxiliares: corpos.map(([a, b]) => [[x, y], [a, b]]),
  });
}

function gerador({ fem, resistencia_interna: r }, { corrente, tensao, resistencia_externa: R }) {
  const curtoCircuito = fem / r;
  const fim = Math.min(curtoCircuito * 1.1, (fem * 1.1) / R);
  return montar({
    x: comZero(curtoCircuito), y: comZero(fem),
    curvas: [reta("gerador (U = E − r·i)", [0, fem], [curtoCircuito, 0]), reta("circuito (U = R·i)", [0, 0], [fim, R * fim])],
    pontos: [ponto(corrente, tensao, "P", "funcionamento"), ponto(0, fem, "E", "circuito aberto", true), ponto(curtoCircuito, 0, "C", "curto-circuito", true)],
    nomesDosEixos: ["i (A)", "U (V)"], notas: ["O circuito funciona onde as duas retas se cruzam."],
  });
}

// A primeira curva é azul, e a segunda, laranja: assim o azul fica sempre com a menor temperatura.
const maisFrioPrimeiro = (i) => (a, b) => a[i] - b[i];

function isotermas({ p1, v1, t1, p2, v2, t2 }) {
  const [x, y] = [comZero(v1 * 1.3, v2 * 1.3), comZero(p1 * 1.3, p2 * 1.3)];
  const curva = (k, t) => ({ nome: `T = ${curto(t)} K`, trechos: tracar((v) => (v > 0 ? k / v : NaN), [0, x[1]], y, [], [v1, v2]) });
  const mesma = Math.abs(t1 - t2) <= 1e-9 * t1;
  const curvas = [[p1 * v1, t1], [p2 * v2, t2]].sort(maisFrioPrimeiro(1));
  return montar({
    x, y, curvas: (mesma ? curvas.slice(0, 1) : curvas).map(([k, t]) => curva(k, t)),
    pontos: [ponto(v1, p1, "1", "estado inicial", true), ponto(v2, p2, "2", "estado final")],
    nomesDosEixos: ["V (L)", "P (atm)"], notas: ["Em cada curva, a temperatura é a mesma em todos os pontos."],
  });
}

function trocaDeCalor({ t1, t2 }, { temperatura_final: final, calor_trocado: q }) {
  if (!q) return undefined;
  return montar({
    x: comZero(q), y: janela([t1, t2, final], 0.2),
    curvas: [["corpo 1", t1], ["corpo 2", t2]].sort(maisFrioPrimeiro(1)).map(([nome, t], i) => reta(`${nome} (${i ? "esfria" : "esquenta"})`, [0, t], [q, final])),
    pontos: [ponto(0, t1, "A", "corpo 1 no início"), ponto(0, t2, "B", "corpo 2 no início"), ponto(q, final, "E", "equilíbrio")],
    nomesDosEixos: ["calor trocado (cal)", "T (°C)"], notas: ["Um corpo esfria e o outro esquenta até as temperaturas ficarem iguais."],
  });
}

// Onda com o começo em uma crista: a mesma conta serve para a oscilação no tempo e para a onda no espaço.
function onda(passo, eixos, nomes, papeis, nota) {
  const x = comZero(passo * 2.2);
  return montar({
    x, y: [-1.5, 1.6], curvas: [reta(nomes[2], ...espalhar(0, x[1], 400, (v) => [v, Math.cos((2 * Math.PI * v) / passo)]))],
    pontos: [ponto(0, 1, nomes[0], papeis[0]), ponto(passo, 1, nomes[1], papeis[1])],
    auxiliares: [[[passo, 0], [passo, 1]]], marcasY: [], nomesDosEixos: eixos, notas: [nota],
  });
}

function fotoeletrico({ trabalho }, { frequencia }) {
  if (!trabalho) return undefined;
  // Em 10¹⁴ Hz, h vale 0,414 eV.
  const [h, f] = [0.414, frequencia / 1e14];
  const corte = trabalho / h;
  const fim = Math.max(f, corte) * 1.25;
  const sai = f > corte;
  return montar({
    x: comZero(fim), y: comZero(h * fim - trabalho), curvas: [reta("energia dos elétrons", [corte, 0], [fim, h * fim - trabalho])],
    pontos: [ponto(corte, 0, "f₀", "frequência mínima", true), ponto(f, sai ? h * f - trabalho : 0, "A", sai ? "esta luz" : "esta luz, que não arranca elétrons")],
    nomesDosEixos: ["f (10¹⁴ Hz)", "Ec (eV)"], notas: ["Abaixo de f₀, nenhum elétron sai, por mais forte que seja a luz."],
  });
}

function gravidadeNaAltitude({ massa, raio, altitude = 0 }, { g }) {
  const f = (h) => (66.7 * massa) / (raio + h) ** 2;
  const fim = Math.max(raio * 2, altitude * 1.4);
  return montar({
    x: comZero(fim), y: comZero(f(0)), curvas: [{ ...reta("gravidade", ...espalhar(0, fim * 1.1, 200, (h) => [h, f(h)])), cor: 3 }],
    pontos: [ponto(0, f(0), "S", "superfície", true), ponto(altitude, g, "P", "ponto calculado")],
    nomesDosEixos: ["h (10⁶ m)", "g (m/s²)"], notas: ["Quanto mais longe do astro, menor a gravidade."],
  });
}

const DOBRO_DA_DISTANCIA = "o dobro da distância";
// Gráficos em um par de eixos: (corpo, valores, proporcao) => o objeto descrito em plano.js.
export const FUNCOES = {
  "encontro-de-moveis": encontro,
  muv: velocidadeNoTempo,
  lancamento: trajetoria,
  "centro-de-massa": centroDeMassa,
  "forca-elastica": (_, { f, k, x }) => proporcional(x, f, "força da mola", ["x (m)", "F (N)"], "este caso", `A área do triângulo embaixo da reta é a energia guardada: ${curto((k * x * x) / 2)} J.`, 2),
  "energia-cinetica": (_, { m, v }) => comparar({ f: (u) => (m * u * u) / 2, x: v, fator: 2, nome: "energia cinética", eixos: ["v (m/s)", "Ec (J)"], papelA: "este caso", papelB: "o dobro da velocidade", nota: "Com o dobro da velocidade, a energia fica 4 vezes maior." }),
  "energia-elastica": (_, { k, x }) => comparar({ f: (u) => (k * u * u) / 2, x, fator: 2, cor: 2, nome: "energia elástica", eixos: ["x (m)", "Eel (J)"], papelA: "este caso", papelB: "o dobro da deformação", nota: "Com o dobro da deformação, a energia fica 4 vezes maior." }),
  "aceleracao-da-gravidade": gravidadeNaAltitude,
  "lei-de-ohm": (_, { U, i }) => proporcional(i, U, "resistor", ["i (A)", "U (V)"], "este caso", "Quanto maior a resistência, mais inclinada é a reta."),
  "gerador-real": gerador,
  "campo-eletrico": (_, { k, q, d }) => comparar({ f: (u) => (k * q) / (u * u), x: d, fator: 2, inicio: 0.2, nome: "campo elétrico", eixos: ["d (m)", "E (N/C)"], papelA: "este caso", papelB: DOBRO_DA_DISTANCIA, nota: "Com o dobro da distância, o campo fica 4 vezes menor." }),
  "potencial-eletrico": (_, { k, q, d }) => comparar({ f: (u) => (k * q) / u, x: d, fator: 2, inicio: 0.2, nome: "potencial elétrico", eixos: ["d (m)", "V (V)"], papelA: "este caso", papelB: DOBRO_DA_DISTANCIA, nota: `Com o dobro da distância, o ${q < 0 ? "valor do potencial, sem o sinal," : "potencial"} cai à metade.` }),
  capacitor: (_, { tensao, carga, energia }) => proporcional(tensao, carga, "capacitor", ["U (V)", "Q (μC)"], "este caso", `A área do triângulo embaixo da reta é a energia armazenada, ${curto(energia)} J.`),
  ondas: (_, { lambda_: passo }) => onda(passo, ["x (m)", "y"], ["C₁", "C₂", "onda"], ["crista", "crista seguinte"], `De uma crista à outra há um comprimento de onda: λ = ${curto(passo)} m. A altura da onda é só ilustrativa.`),
  "periodo-de-oscilacao": (_, { periodo }) => onda(periodo, ["t (s)", "x"], ["A", "B", "posição"], ["começo", "volta ao começo"], `De A até B passa um período: T = ${curto(periodo)} s. O tamanho da oscilação é só ilustrativo.`),
  "energia-do-foton": fotoeletrico,
  "equilibrio-termico": trocaDeCalor,
  gases: (_, valores) => isotermas(valores),
};

/* ---------- peças dos desenhos ---------- */

const medidas = (larga, alta, estreita = alta) => (telaEstreita() ? [360, estreita] : [larga, alta]);
const linha = (d, classe = "traco") => svg("path", { d, class: classe });
const bola = (cx, cy, r, classe = "ponto") => svg("circle", { cx, cy, r, class: classe });
const caixa = (x, y, width, height, classe = "barra") => svg("rect", { x, y, width, height, class: classe });

// Textos que nunca passam das bordas laterais do quadro.
const escritor = (L) => (x, y, texto, ancora = "middle") => {
  const largura = texto.length * 8.2;
  const antes = ancora === "end" ? largura : ancora === "start" ? 0 : largura / 2;
  return svg("text", { x: Math.max(antes + 5, Math.min(L - 5 - largura + antes, x)), y, style: ancora === "middle" ? undefined : `text-anchor: ${ancora}` }, texto);
};

// A ponta fica com a cor da haste.
function seta(x1, y1, x2, y2, classe = "traco") {
  const d = Math.hypot(x2 - x1, y2 - y1);
  if (d < 1) return [];
  const [ux, uy] = [(x2 - x1) / d, (y2 - y1) / d];
  const ponta = Math.min(classe.startsWith("curva") ? 15 : 12, d * 0.7);
  const meia = ponta * 0.42;
  const [bx, by] = [x2 - ux * ponta, y2 - uy * ponta];
  return [linha(`M${x1} ${y1}L${bx} ${by}`, classe), linha(`M${x2} ${y2}L${bx - uy * meia} ${by + ux * meia}L${bx + uy * meia} ${by - ux * meia}Z`, `ponta ${classe.match(/cor-\d/)?.[0] ?? ""}`.trim())];
}

// Seta larga: a espessura representa a quantidade.
function fluxo(x1, y1, x2, y2, largura, cor = "") {
  const d = Math.hypot(x2 - x1, y2 - y1);
  const [ux, uy] = [(x2 - x1) / d, (y2 - y1) / d];
  const [m, p] = [largura / 2, largura / 2 + 7];
  const corpo = d - 18;
  const em = (ao, lado) => `${x1 + ux * ao - uy * lado} ${y1 + uy * ao + ux * lado}`;
  return linha(`M${em(0, m)}L${em(corpo, m)}L${em(corpo, p)}L${em(d, 0)}L${em(corpo, -p)}L${em(corpo, -m)}L${em(0, -m)}Z`, `barra ${cor}`.trim());
}

// Medida com uma seta em cada ponta.
const cota = (x1, y1, x2, y2, cor = "") => [[x1, y1], [x2, y2]].flatMap((ponta) => seta((x1 + x2) / 2, (y1 + y2) / 2, ...ponta, `traco fino ${cor}`.trim()));

// Arco de um ângulo ao outro, em graus, no sentido anti-horário a partir da horizontal.
function arco(cx, cy, r, de, ate, cor = "") {
  const em = (g) => `${cx + r * Math.cos(radianos(g))} ${cy - r * Math.sin(radianos(g))}`;
  return linha(`M${em(de)}A${r} ${r} 0 ${ate - de > 180 ? 1 : 0} 0 ${em(Math.min(ate, de + 359.9))}`, `traco sem-fundo ${cor}`.trim());
}

const figura = (L, A, descricao, partes, legenda) => {
  // Os textos ficam por cima das linhas.
  const ordem = [...partes.filter((p) => p.tagName !== "text"), ...partes.filter((p) => p.tagName === "text")];
  return criar("figure", "grafico", quadro(L, A, descricao, ...ordem), criar("figcaption", "", legenda));
};

const FORA_DE_ESCALA = " Desenho fora de escala: as medidas são muito diferentes entre si.";
// Tamanhos proporcionais aos valores. O que ficaria pequeno demais ganha um mínimo, e o desenho avisa.
function proporcoes(valores, maior, menor) {
  const teto = Math.max(...valores.map(Math.abs));
  const exatos = valores.map((v) => (Math.abs(v) / teto) * maior);
  return { tamanhos: exatos.map((t, i) => (valores[i] ? Math.max(t, menor) : 0)), fora: exatos.some((t, i) => valores[i] && t < menor) };
}

/* ---------- desenhos dos resultados ---------- */

function somaDeVetores({ a, b, angulo }, { soma }) {
  if (Math.max(a, b) / Math.min(a, b) > 40) return undefined;
  const nomes = [`a = ${curto(a)}`, `b = ${curto(b)}`, `S = ${curto(soma)}`];
  const descricao = `Vetores com ângulo de ${curto(angulo)}°: ${nomes.join(", ")}.`;
  if (angulo === 0 || angulo === 180) {
    const [L, A] = medidas(600, 210);
    const escrever = escritor(L);
    const fim = angulo ? a - b : a + b;
    const [de, ate] = [Math.min(0, fim), Math.max(a, fim)];
    const px = (v) => 40 + ((v - de) / (ate - de)) * (L - 80);
    const linhas = [[0, a, `curva ${PRIMEIRO}`], [a, fim, `curva ${SEGUNDO}`], [0, fim, `curva ${SOMA}`]];
    return figura(L, A, descricao, [
      linha(`M${px(a)} 50V110M${px(0)} 50V175M${px(fim)} 110V175`, "traco escondido"),
      ...linhas.flatMap(([x1, x2, classe], i) => [...(soma || i < 2 ? seta(px(x1), 50 + i * 62, px(x2), 50 + i * 62, classe) : [bola(px(0), 174, 5)]), escrever((px(x1) + px(x2)) / 2, 38 + i * 62, nomes[i])]),
    ], `O vetor b começa onde o a termina. ${soma ? "S vai do começo de a ao fim de b." : "Ele volta ao começo: a soma é zero."}`);
  }
  const [L, A] = medidas(600, 330, 290);
  const escrever = escritor(L);
  const [bx, by] = [b * Math.cos(radianos(angulo)), b * Math.sin(radianos(angulo))];
  const [de, ate] = [Math.min(0, bx, a + bx), Math.max(a, a + bx)];
  const escala = Math.min((L - 170) / (ate - de), (A - 90) / by);
  const px = (x) => L / 2 + (x - (de + ate) / 2) * escala;
  const py = (y) => A / 2 + 5 - (y - by / 2) * escala;
  const [ox, oy] = [px(0), py(0)];
  const direcao = (Math.atan2(by, a + bx) * 180) / Math.PI;
  // O ângulo é escrito no maior espaço entre os vetores, longe de S.
  const [vao, meio] = direcao > angulo / 2 ? [direcao, direcao / 2] : [angulo - direcao, (angulo + direcao) / 2];
  const r = Math.min(34, a * escala * 0.5, b * escala * 0.5);
  const longe = Math.max(r + 22, 24 / Math.sin(radianos(Math.min(90, vao / 2))));
  const cabe = vao > 25 && longe < Math.min(a, b) * escala;
  return figura(L, A, descricao, [
    // Os lados tracejados repetem b, a partir do fim de a, e a, a partir do fim de b.
    linha(`M${px(a)} ${py(0)}L${px(a + bx)} ${py(by)}`, `traco escondido ${SEGUNDO}`), linha(`M${px(bx)} ${py(by)}L${px(a + bx)} ${py(by)}`, `traco escondido ${PRIMEIRO}`),
    arco(ox, oy, r, 0, angulo),
    ...seta(ox, oy, px(a), py(0), `curva ${PRIMEIRO}`), ...seta(ox, oy, px(bx), py(by), `curva ${SEGUNDO}`), ...seta(ox, oy, px(a + bx), py(by), `curva ${SOMA}`),
    escrever((ox + px(a)) / 2, oy + 24, nomes[0]),
    escrever(px(bx / 2) - 12 * Math.sin(radianos(angulo)), py(by / 2) - (angulo > 90 ? -14 : 8), nomes[1], "end"),
    escrever(px(a + bx), py(by) - 12, nomes[2]),
    ...(cabe ? [escrever(ox + longe * Math.cos(radianos(meio)), oy - longe * Math.sin(radianos(meio)) + 5, `${curto(angulo)}°`)] : []),
  ], "S, em verde, é a diagonal do paralelogramo formado por a e b. Cada lado tracejado repete o vetor da mesma cor.");
}

function decomposicao({ modulo, angulo }, { x, y }) {
  const [L, A] = medidas(600, 340, 310);
  const escrever = escritor(L);
  const minimo = modulo * 0.3;
  const escala = Math.min((L - 220) / Math.max(Math.abs(x), minimo), (A - 130) / Math.max(Math.abs(y), minimo));
  const [ox, oy] = [L / 2 - (x * escala) / 2, A / 2 + (y * escala) / 2];
  const [fx, fy] = [ox + x * escala, oy - y * escala];
  const [direita, acima] = [x >= 0 ? 1 : -1, y >= 0 ? 1 : -1];
  const partes = [
    // Os eixos param onde estão Vx e Vy, para o tracejado aparecer.
    linha(`M14 ${oy}H${Math.min(ox, fx)}M${Math.max(ox, fx)} ${oy}H${L - 14}M${ox} 14V${Math.min(oy, fy)}M${ox} ${Math.max(oy, fy)}V${A - 14}`, "eixo"),
    linha(`M${fx} ${oy}V${fy}H${ox}`, "traco escondido"),
    ...seta(ox, oy, fx, oy, `curva segunda ${MOVIMENTO}`), ...seta(ox, oy, ox, fy, `curva segunda ${MOVIMENTO}`), ...seta(ox, oy, fx, fy, `curva ${MOVIMENTO}`),
    escrever(L - 12, oy - 8, "x", "end"), escrever(ox + 8, 26, "y", "start"),
    escrever(fx + direita * 8, fy - acima * 12 + (acima < 0 ? 10 : 0), `V = ${curto(modulo)}`, Math.abs(x) < minimo ? (direita > 0 ? "start" : "end") : "middle"),
  ];
  if (Math.abs(x) * escala > 4) partes.push(escrever((ox + fx) / 2, oy + (acima > 0 ? 24 : -14), `Vx = ${curto(x)}`));
  if (Math.abs(y) * escala > 4) partes.push(escrever(ox - direita * 12, (oy + fy) / 2 + 5, `Vy = ${curto(y)}`, direita > 0 ? "end" : "start"));
  if (angulo > 0) {
    partes.push(arco(ox, oy, 26, 0, angulo));
    if (angulo >= 28) {
      // Longe de V e do nome de Vx.
      const meio = radianos(angulo > 270 ? 140 : Math.min(angulo / 2, 40));
      partes.push(escrever(ox + 50 * Math.cos(meio), oy - 50 * Math.sin(meio) + 8, `${curto(angulo)}°`));
    }
  }
  return figura(L, A, `Vetor de módulo ${curto(modulo)} a ${curto(angulo)}° do eixo x: Vx = ${curto(x)} e Vy = ${curto(y)}.`, partes,
    "Vx e Vy, tracejados, são as sombras do vetor V nos eixos x e y.");
}

function bloco({ angulo = 0, forca = 0 }, { peso, normal, atrito }) {
  const [L, A] = medidas(600, 390, 370);
  const escrever = escritor(L);
  const t = radianos(angulo);
  const [u, n] = [[Math.cos(t), -Math.sin(t)], [-Math.sin(t), -Math.cos(t)]]; // ao longo do plano, para cima, e para fora dele
  const chao = A - 95;
  const rampa = Math.min((L * 0.62) / Math.cos(t), angulo ? 190 / Math.sin(t) : Infinity);
  const [x0, y0] = [L / 2 - (rampa * u[0]) / 2, chao];
  const lado = 46;
  const base = [x0 + (rampa / 2) * u[0], y0 + (rampa / 2) * u[1]];
  const em = (ao, fora) => [base[0] + u[0] * ao + n[0] * fora, base[1] + u[1] * ao + n[1] * fora];
  const cantos = [[-lado / 2, 1], [lado / 2, 1], [lado / 2, lado], [-lado / 2, lado]].map(([a, f]) => em(a, f).join(" "));
  const escala = 88 / Math.max(peso, Math.abs(forca), atrito);
  const partes = [
    angulo ? linha(`M${x0} ${y0}H${x0 + rampa * u[0]}V${y0 + rampa * u[1]}Z`, "traco sombra") : linha(`M20 ${chao}H${L - 20}`),
    linha(`M${cantos.join("L")}Z`, "traco cheio"),
  ];
  if (angulo) partes.push(arco(x0, y0, 34, 0, angulo), escrever(x0 - 8, y0 - 4, `${curto(angulo)}°`, "end"));
  const ocultas = [];
  // Sentido do atrito: contra o movimento que haveria sem ele.
  const resultante = forca - peso * Math.sin(t);
  // O nome do peso não fica em cima da linha do chão.
  const noChao = Math.abs(em(0, lado / 2)[1] + peso * escala - 5 - chao) < 12;
  const forcas = [
    ["P", peso, em(0, lado / 2), [0, 1], [10, noChao ? 18 : 0, "start"], PESO],
    ["N", normal, em(0, lado), n, [angulo ? -4 : 0, -10, "middle"], PESO],
    ["F", Math.abs(forca), em((Math.sign(forca) * lado) / 2, lado * 0.72), u.map((c) => c * Math.sign(forca)), forca > 0 ? [6, -12, "middle"] : angulo ? [-10, 4, "end"] : [-6, -14, "middle"], FORCA],
    ["Fat", atrito, em((-Math.sign(resultante) * lado) / 2, 5), u.map((c) => c * -Math.sign(resultante)), resultante > 0 ? [-8, -6, "end"] : [8, angulo ? 20 : -6, "start"], ATRITO],
  ];
  for (const [nome, valor, [x, y], [dx, dy], [ax, ay, ancora], cor] of forcas) {
    if (!valor) continue;
    const tamanho = valor * escala;
    if (tamanho < 7) { ocultas.push(nome); continue; }
    const [fx, fy] = [x + dx * tamanho, y + dy * tamanho];
    partes.push(...seta(x, y, fx, fy, `curva ${cor}`), escrever(fx + ax, fy + ay, `${nome} = ${curto(valor)} N`, ancora));
  }
  return figura(L, A, `Bloco ${angulo ? `em um plano inclinado de ${curto(angulo)}°` : "em um plano horizontal"}, com peso ${curto(peso)} N, normal ${curto(normal)} N, força ${curto(forca)} N e atrito ${curto(atrito)} N.`, partes,
    `O tamanho de cada seta segue o valor da força. Em roxo, o peso P e a normal N${forca ? "; em laranja, a força aplicada F" : ""}${atrito ? "; em verde, o atrito Fat" : ""}.${ocultas.length ? ` ${ocultas.join(" e ")} não aparece${ocultas.length > 1 ? "m" : ""}: ${ocultas.length > 1 ? "são pequenas" : "é pequena"} demais perto das outras forças.` : ""}`);
}

function colisao({ m1, v1, m2, v2 = 0 }, { v1: f1, v2: f2 }) {
  const [L, A] = medidas(600, 290);
  const escrever = escritor(L);
  const { tamanhos } = proporcoes([Math.cbrt(m1), Math.cbrt(m2)], 48, 24);
  const maior = Math.max(...[v1, v2, f1, f2].map(Math.abs));
  const comprimento = (v) => (v / maior) * L * 0.17;
  const juntos = Math.abs(f1 - f2) <= 1e-9 * maior;
  const cena = (titulo, chao, velocidades, nomes, colados) => {
    const centros = colados ? [L / 2 - tamanhos[0] / 2, L / 2 + tamanhos[1] / 2] : [L * 0.27, L * 0.73];
    const setaDe = (x, v, nome, y, cor = "") => [...(Math.abs(comprimento(v)) > 2 ? seta(x - comprimento(v) / 2, y, x + comprimento(v) / 2, y, `curva ${cor}`.trim()) : []), escrever(x, y - 12, `${nome} = ${curto(v)} m/s`)];
    return [
      escrever(10, chao - 98, titulo, "start"), linha(`M20 ${chao}H${L - 20}`),
      ...centros.flatMap((x, i) => [caixa(x - tamanhos[i] / 2, chao - tamanhos[i], tamanhos[i], tamanhos[i], `barra ${PAR[i]}`), escrever(x, chao + 19, `m${indice(i + 1)}`)]),
      ...(colados ? setaDe(L / 2, velocidades[0], "v'", chao - 60) : centros.flatMap((x, i) => setaDe(x, velocidades[i], nomes[i], chao - 60, PAR[i]))),
    ];
  };
  return figura(L, A, `Antes: v₁ = ${curto(v1)} e v₂ = ${curto(v2)} m/s. Depois: v₁' = ${curto(f1)} e v₂' = ${curto(f2)} m/s.`, [
    ...cena("Antes", 118, [v1, v2], ["v₁", "v₂"], false), ...cena("Depois", 258, [f1, f2], ["v₁'", "v₂'"], juntos),
  ], `O corpo 1 é o azul, e o corpo 2, o laranja. O tamanho de cada seta segue o valor da velocidade. ${juntos ? (Math.abs(f1) > 1e-9 * maior ? "Os corpos seguem juntos." : "Os corpos param juntos.") : "Para a direita, a velocidade é positiva."}`);
}

function alavanca(_, { f1, f2, d1, d2 }) {
  const [L, A] = medidas(600, 250);
  const escrever = escritor(L);
  const distancias = proporcoes([d1, d2], 100, 24);
  const forcas = proporcoes([f1, f2], 75, 16);
  const total = L - 120;
  const parte = (total * distancias.tamanhos[0]) / (distancias.tamanhos[0] + distancias.tamanhos[1]);
  const [e, apoio, d, barra] = [60, 60 + parte, L - 60, 130];
  return figura(L, A, `Alavanca: ${curto(f1)} N a ${curto(d1)} m do apoio equilibra ${curto(f2)} N a ${curto(d2)} m.`, [
    caixa(e - 8, barra - 5, total + 16, 10), linha(`M${apoio} ${barra + 6}l20 36h-40z`, "traco cheio"),
    ...[e, d].flatMap((x, i) => seta(x, barra - 6 - forcas.tamanhos[i], x, barra - 6, `curva ${PAR[i]}`)),
    escrever(e, barra - 18 - forcas.tamanhos[0], `F₁ = ${curto(f1)} N`), escrever(d, barra - 18 - forcas.tamanhos[1], `F₂ = ${curto(f2)} N`),
    ...cota(e, 192, apoio - 2, 192, PRIMEIRO), ...cota(apoio + 2, 192, d, 192, SEGUNDO),
    escrever((e + apoio) / 2, 216, `d₁ = ${curto(d1)} m`), escrever((d + apoio) / 2, parte > total * 0.68 || parte < total * 0.32 ? 236 : 216, `d₂ = ${curto(d2)} m`),
  ], `Cada força tem a cor da sua distância ao apoio. Os momentos dos dois lados são iguais: ${curto(f1 * d1)} N·m. Quanto mais perto do apoio, maior precisa ser a força.${distancias.fora || forcas.fora ? FORA_DE_ESCALA : ""}`);
}

function prensa(_, { f1, f2, a1, a2 }) {
  const [L, A] = medidas(600, 300);
  const escrever = escritor(L);
  // A largura do êmbolo é o diâmetro, que cresce com a raiz da área.
  const larguras = proporcoes([Math.sqrt(a1), Math.sqrt(a2)], L * 0.34, 22);
  const forcas = proporcoes([f1, f2], 70, 14);
  const [w1, w2] = larguras.tamanhos;
  const vao = L * 0.16;
  const x1 = (L - w1 - w2 - vao) / 2;
  const x2 = x1 + w1 + vao;
  const [topo, nivel, canal, fundo] = [118, 140, 215, 245];
  return figura(L, A, `Prensa: ${curto(f1)} N em ${curto(a1)} m² sustentam ${curto(f2)} N em ${curto(a2)} m².`, [
    linha(`M${x1} ${nivel}V${fundo}H${x2 + w2}V${nivel}H${x2}V${canal}H${x1 + w1}V${nivel}Z`, "sombra"),
    linha(`M${x1} ${topo}V${fundo}H${x2 + w2}V${topo}M${x1 + w1} ${topo}V${canal}H${x2}V${topo}`, "traco sem-fundo"),
    caixa(x1 + 1, nivel - 10, w1 - 2, 12, `barra ${PRIMEIRO}`), caixa(x2 + 1, nivel - 10, w2 - 2, 12, `barra ${SEGUNDO}`),
    ...seta(x1 + w1 / 2, nivel - 12 - forcas.tamanhos[0], x1 + w1 / 2, nivel - 12, `curva ${PRIMEIRO}`), ...seta(x2 + w2 / 2, nivel - 12, x2 + w2 / 2, nivel - 12 - forcas.tamanhos[1], `curva ${SEGUNDO}`),
    escrever(x1 + w1 / 2, nivel - 24 - forcas.tamanhos[0], `F₁ = ${curto(f1)} N`), escrever(x2 + w2 / 2, nivel - 24 - forcas.tamanhos[1], `F₂ = ${curto(f2)} N`),
    escrever(x1 + w1 / 2, fundo + 24, `A₁ = ${curto(a1)} m²`), escrever(x2 + w2 / 2, fundo + 24, `A₂ = ${curto(a2)} m²`),
  ], `F₁ empurra o líquido, que empurra o outro êmbolo com F₂. A pressão é a mesma nos dois lados: ${curto(f1 / a1)} Pa.${larguras.fora || forcas.fora ? FORA_DE_ESCALA : ""}`);
}

function trabalho({ forca, deslocamento, angulo = 0 }, { trabalho: valor }) {
  if (!forca || !deslocamento) return undefined;
  const [L, A] = medidas(600, 260);
  const escrever = escritor(L);
  const [chao, x, r] = [195, L * (angulo > 90 ? 0.5 : 0.42), 118];
  const [ox, oy] = [x, chao - 24];
  const t = radianos(angulo);
  const [fx, fy] = [ox + r * Math.cos(t), oy - r * Math.sin(t)];
  const inclinada = angulo > 0 && angulo < 180;
  const partes = [
    linha(`M20 ${chao}H${L - 20}`), caixa(x - 34, chao - 48, 68, 48), bola(ox, oy, 3),
    ...seta(x - 34, chao + 20, Math.min(L - 30, x + 160), chao + 20, `curva ${MOVIMENTO}`), escrever(x + 50, chao + 44, `d = ${curto(deslocamento)} m`),
    ...seta(ox, oy, fx, fy, `curva ${FORCA}`),
    escrever(fx + (inclinada ? 0 : Math.cos(t) * 20), fy - 14, `F = ${curto(forca)} N`),
  ];
  if (inclinada) {
    partes.push(arco(ox, oy, 52, 0, angulo));
    // Só a parte de F na direção do movimento realiza trabalho. Se ela for pequena, o nome não cabe.
    const projecao = Math.abs(Math.cos(t)) > 0.45;
    if (!projecao || angulo > 90) partes.push(linha(`M${ox} ${oy}H${ox + r}`, "traco escondido"));
    if (projecao) {
      partes.push(linha(`M${fx} ${fy}V${oy}`, "traco escondido"), ...seta(ox, oy, fx, oy, `curva segunda ${FORCA}`), escrever(fx + Math.sign(Math.cos(t)) * 6, oy + 5, "F·cos θ", angulo < 90 ? "start" : "end"));
    }
    const meio = radianos(angulo / 2);
    if (angulo >= 30) {
      const texto = `${curto(angulo)}°`;
      const x = ox + 78 * Math.cos(meio);
      // O ângulo não fica em cima da linha que desce de F.
      const longe = texto.length * 4.1 + 6;
      partes.push(escrever(projecao && Math.abs(x - fx) < longe ? fx + longe : x, oy - 78 * Math.sin(meio) + 5, texto));
    }
  }
  const efeito = valor > 0 ? "A força ajuda o movimento: o trabalho é positivo." : valor < 0 ? "A força atrapalha o movimento: o trabalho é negativo." : "A força é perpendicular ao movimento: o trabalho é zero.";
  return figura(L, A, `Força de ${curto(forca)} N a ${curto(angulo)}° do deslocamento de ${curto(deslocamento)} m.`, partes, `${efeito} O ângulo é o real; o tamanho das setas é só ilustrativo.`);
}

// Corpo que gira no sentido anti-horário: a velocidade é tangente, e a outra seta aponta para o centro.
function giro([L, A, R], textos, legenda, paraOCentro) {
  const escrever = escritor(L);
  const [cx, cy] = [L / 2, A / 2 + 12];
  const c = Math.SQRT1_2;
  const [x, y] = [cx + R * c, cy - R * c];
  const [xr, yr] = [cx - R * c, cy + R * c];
  return figura(L, A, `Movimento circular: ${textos.join(", ")}.`, [
    bola(cx, cy, R, "contorno"), linha(`M${cx} ${cy}L${xr} ${yr}`, "traco escondido"), bola(cx, cy, 3),
    ...seta(x, y, x - R * 0.72 * c, y - R * 0.72 * c, `curva ${MOVIMENTO}`), ...seta(x, y, x - R * 0.62 * c, y + R * 0.62 * c, `curva ${paraOCentro}`), bola(x, y, 8),
    escrever(x - R * 0.72 * c - 8, y - R * 0.72 * c, textos[0], "end"),
    escrever(x - R * 0.62 * c, y + R * 0.62 * c + 16, textos[1]), escrever((cx + xr) / 2 + 8, (cy + yr) / 2 + 14, textos[2], "start"),
  ], legenda);
}

function energiaMecanica({ v0 = 0, massa }, { energia_mecanica: total, cinetica_final: ec, potencial_final: ep }) {
  const ec0 = (massa * v0 * v0) / 2;
  const ep0 = total - ec0;
  const folga = 1e-9 * total;
  if (!(total > 0) || Math.min(ec0, ep0, ec, ep) < -folga) return undefined;
  const [L, A] = medidas(600, 150);
  const escrever = escritor(L);
  const largo = L - 90;
  const cena = (nome, y, cinetica, potencial) => {
    const corte = (largo * Math.max(0, cinetica)) / total;
    // Se o nome não couber na parte dele, fica só o valor.
    const parte = (x, largura, nomeDaEnergia, valor) => [`${nomeDaEnergia} = ${curto(valor)} J`, `${curto(valor)} J`]
      .filter((texto) => largura > texto.length * 8.2 + 8).slice(0, 1).map((texto) => escrever(x + largura / 2, y + 27, texto));
    return [escrever(66, y + 27, nome, "end"), caixa(74, y, corte, 42, `barra ${CINETICA}`), caixa(74 + corte, y, largo - corte, 42, `barra ${POTENCIAL}`),
      ...parte(74, corte, "Ec", cinetica), ...parte(74 + corte, largo - corte, "Ep", potencial)];
  };
  return figura(L, A, `No início, Ec = ${curto(ec0)} J e Ep = ${curto(ep0)} J. No fim, Ec = ${curto(ec)} J e Ep = ${curto(ep)} J.`,
    [...cena("Início", 20, ec0, ep0), ...cena("Fim", 86, ec, ep)],
    `À esquerda, em azul, fica a energia cinética Ec; à direita, em laranja, a potencial Ep. O total, ${curto(total)} J, não muda.`);
}

function orbitas(_, { r1, r2, t1, t2 }) {
  if (Math.max(r1, r2) / Math.min(r1, r2) > 12) return undefined;
  const [L, A] = medidas(600, 340);
  const escrever = escritor(L);
  const [cx, cy] = [L / 2, A / 2];
  const escala = 135 / Math.max(r1, r2);
  const corpo = (r, graus, i, t) => {
    const [x, y] = [cx + r * escala * Math.cos(radianos(graus)), cy - r * escala * Math.sin(radianos(graus))];
    const lado = Math.cos(radianos(graus)) > 0 ? 1 : -1;
    return [bola(cx, cy, r * escala, `contorno ${PAR[i - 1]}`), linha(`M${cx} ${cy}L${x} ${y}`, `traco escondido ${PAR[i - 1]}`), bola(x, y, 6, `ponto ${PAR[i - 1]}`),
      escrever(x + lado * 12, y - (graus < 180 ? 8 : -18), `R${indice(i)} = ${curto(r)}`, lado > 0 ? "start" : "end"), escrever(x + lado * 12, y + (graus < 180 ? 10 : 36), `T${indice(i)} = ${curto(t)}`, lado > 0 ? "start" : "end")];
  };
  return figura(L, A, `Órbitas de raios ${curto(r1)} e ${curto(r2)}, com períodos ${curto(t1)} e ${curto(t2)}.`, [
    ...corpo(r1, 40, 1, t1), ...corpo(r2, 220, 2, t2), bola(cx, cy, 8, "ponto vazado"),
  ], "As duas órbitas estão na mesma escala. Quanto maior o raio, mais tempo leva a volta.");
}

// Resistores (ziguezague) ou capacitores (duas placas) ligados a uma fonte ou a dois terminais.
function circuito({ nomes, textos, serie, capacitor, fonte, legenda, descricao }) {
  const n = nomes.length;
  const temCorrente = fonte && !capacitor;
  if (n > 8) return undefined;
  const [L, A] = medidas(600, 230);
  const escrever = escritor(L);
  // Desenhada na horizontal, com o centro em (0, 0), e girada quando o ramo é vertical.
  const peca = (x, y, de, vertical) => {
    const giroDaPeca = vertical ? `rotate(90 ${x} ${y})` : undefined;
    const meia = 18;
    const d = capacitor ? `M${x - de} ${y}H${x - 5}M${x - 5} ${y - 14}V${y + 14}M${x + 5} ${y - 14}V${y + 14}M${x + 5} ${y}H${x + de}`
      : `M${x - de} ${y}H${x - meia}l3 -8l6 16l6 -16l6 16l6 -16l6 16l3 -8H${x + de}`;
    return svg("path", { d, class: "traco sem-fundo", transform: giroDaPeca });
  };
  const bateria = (x, y, vertical, de) => {
    const giroDaPeca = vertical ? `rotate(90 ${x} ${y})` : undefined;
    // Sem tensão informada, ficam só os dois terminais.
    return fonte ? [svg("path", { d: `M${x - de} ${y}H${x - 4}M${x + 4} ${y}H${x + de}`, class: "traco sem-fundo", transform: giroDaPeca }),
      svg("path", { d: `M${x - 4} ${y - 16}V${y + 16}M${x + 4} ${y - 8}V${y + 8}`, class: `curva ${TENSAO}`, transform: giroDaPeca })]
      : [svg("path", { d: `M${x - de} ${y}H${x - 22}M${x + 22} ${y}H${x + de}`, class: "traco", transform: giroDaPeca }), ...(vertical ? [bola(x, y - 18, 4, "ponto vazado"), bola(x, y + 18, 4, "ponto vazado")] : [bola(x - 18, y, 4, "ponto vazado"), bola(x + 18, y, 4, "ponto vazado")])];
  };
  const partes = [];
  if (serie) {
    const [e, d, cima, baixo] = [24, L - 24, 70, 170];
    const passo = (d - e) / n;
    const cabem = textos.every((t) => t.every((s) => s.length * 8.2 + 6 < passo));
    partes.push(linha(`M${e} ${cima}V${baixo}M${d} ${cima}V${baixo}`), ...bateria(L / 2, baixo, false, L / 2 - e));
    nomes.forEach((nome, i) => {
      const x = e + passo * (i + 0.5);
      partes.push(peca(x, cima, passo / 2, false), escrever(x, cima - 24, nome));
      if (cabem) textos[i].forEach((s, k) => partes.push(escrever(x, cima + 34 + k * 19, s)));
    });
    if (fonte) partes.push(escrever(L / 2, baixo + 38, fonte));
    // A corrente sai do polo positivo, que é o traço maior da fonte.
    if (temCorrente) partes.push(...seta(e, 146, e, 108, `curva ${CORRENTE}`), escrever(e + 14, 130, "i"));
  } else {
    const [e, cima, baixo] = [44, 28, 178];
    const passo = (L - e - 84) / n;
    const fim = e + passo * n;
    const cabem = textos.every((t) => t.every((s) => s.length * 8.2 + 24 < passo + 8));
    partes.push(linha(`M${e} ${cima}H${fim}M${e} ${baixo}H${fim}`), ...bateria(e, 103, true, 75));
    nomes.forEach((nome, i) => {
      const x = e + passo * (i + 1);
      partes.push(peca(x, 103, 75, true), ...(i < n - 1 ? [bola(x, cima, 3), bola(x, baixo, 3)] : []));
      // Com os ramos muito juntos, o nome ao lado ficaria em cima do próximo: ele vai para o alto do ramo.
      if (passo < 45) { partes.push(escrever(x, cima - 11, nome)); return; }
      const linhas = cabem ? [nome, ...textos[i]] : [nome];
      linhas.forEach((s, k) => partes.push(escrever(x + (cabem ? 20 : 16), 108 + (k - (linhas.length - 1) / 2) * 19, s, "start")));
    });
    if (fonte) partes.push(escrever(e, baixo + 30, fonte));
    if (temCorrente) partes.push(...seta(e + 2, cima, e + Math.min(passo - 4, 44), cima, `curva ${CORRENTE}`), escrever(e + Math.min(passo - 4, 44) / 2, cima + 19, "i"));
  }
  return figura(L, A, descricao, partes, legenda);
}

function resistores({ resistores: lista, associacao, tensao }, { corrente_total: total, resistores: ramos }) {
  const serie = associacao === "serie";
  const textos = lista.map((r, i) => [`${curto(r)} Ω`, ...(ramos ? [serie ? `${curto(ramos[i].tensao)} V` : `${curto(ramos[i].corrente)} A`] : [])]);
  const regra = serie ? "Há um só caminho: a corrente é a mesma em todos, e a tensão se divide." : "Cada resistor fica em um caminho: a tensão é a mesma em todos, e a corrente se divide.";
  return circuito({ nomes: lista.map((_, i) => `R${indice(i + 1)}`), textos, serie, fonte: tensao && `U = ${curto(tensao)} V`,
    descricao: `Circuito com ${lista.length} resistores em ${serie ? "série" : "paralelo"}: ${lista.map((r) => `${curto(r)} Ω`).join(", ")}.`,
    legenda: `${regra}${total ? ` Corrente total, que sai da fonte: i = ${curto(total)} A.` : ""}` });
}

function capacitores({ capacitancias: lista, associacao, tensao }, { carga }) {
  const serie = associacao === "serie";
  const textos = lista.map((c) => [`${curto(c)} μF`, ...(tensao ? [serie ? `${curto(carga / c)} V` : `${curto(c * tensao)} μC`] : [])]);
  return circuito({ nomes: lista.map((_, i) => `C${indice(i + 1)}`), textos, serie, capacitor: true, fonte: tensao && `U = ${curto(tensao)} V`,
    descricao: `Circuito com ${lista.length} capacitores em ${serie ? "série" : "paralelo"}: ${lista.map((c) => `${curto(c)} μF`).join(", ")}.`,
    legenda: serie ? "Em série, todos têm a mesma carga, e as tensões se somam." : "Em paralelo, todos têm a mesma tensão, e as cargas se somam." });
}

function cargas(_, { f, q1, q2, d }) {
  const [L, A] = medidas(600, 270);
  const escrever = escritor(L);
  const [e, dir, r, comprimento] = [L * 0.32, L * 0.68, 17, L * 0.12];
  const par = (y, sinal, sentido) => [
    ...[[e, "+", -1], [dir, sinal, 1]].flatMap(([x, s, lado]) => [bola(x, y, r, `traco cheio ${s === "+" ? POSITIVA : NEGATIVA}`), svg("text", { x, y: y + 7, class: "nome" }, s),
      ...seta(x + lado * sentido * (r + 3), y, x + lado * sentido * (r + 3 + comprimento), y, "curva")]),
  ];
  return figura(L, A, `Duas cargas a ${curto(d)} m, com força de ${curto(f)} N em cada uma.`, [
    escrever(L / 2, 26, "Mesmo sinal: repulsão"), ...par(62, "+", 1),
    escrever(L / 2, 124, "Sinais opostos: atração"), ...par(160, "−", -1),
    linha(`M${e} 182V212M${dir} 182V212`, "traco escondido"), ...cota(e, 208, dir, 208),
    escrever(L / 2, 232, `d = ${curto(d)} m`), escrever(L / 2, 256, `F = ${curto(f)} N em cada carga`),
  ], `As duas forças têm o mesmo valor, mesmo com cargas diferentes (${curto(q1)} C e ${curto(q2)} C).`);
}

function harmonico({ tipo, comprimento, harmonico: N = 1 }, { comprimento_de_onda: passo }) {
  if (N > 20) return undefined;
  const [L, A] = medidas(600, 230);
  const escrever = escritor(L);
  const [e, d, y, amplitude] = [36, L - 36, 100, 40];
  const forma = { corda: (s) => Math.sin(N * Math.PI * s), aberto: (s) => Math.cos(N * Math.PI * s), fechado: (s) => Math.sin((N * Math.PI * s) / 2) }[tipo];
  const nos = { corda: N + 1, aberto: N, fechado: (N + 1) / 2 }[tipo];
  const lugarDoNo = { corda: (k) => k / N, aberto: (k) => (k + 0.5) / N, fechado: (k) => (2 * k) / N }[tipo];
  const curva = (sinal, classe) => linha(`M${espalhar(0, 1, 300, (s) => `${(e + s * (d - e)).toFixed(1)} ${(y - sinal * amplitude * forma(s)).toFixed(1)}`).join("L")}`, classe);
  const partes = [curva(-1, `traco escondido ${ONDA}`), curva(1, `curva ${ONDA}`), ...Array.from({ length: nos }, (_, k) => bola(e + lugarDoNo(k) * (d - e), y, 5, `ponto ${DESTAQUE}`))];
  if (tipo !== "corda") partes.unshift(linha(`M${e} ${y - 52}H${d}M${e} ${y + 52}H${d}${tipo === "fechado" ? `M${e} ${y - 52}V${y + 52}` : ""}`));
  partes.push(...cota(e, 182, d, 182), escrever((e + d) / 2, 206, `L = ${curto(comprimento)} m`));
  if (passo <= comprimento * (1 + 1e-9)) {
    const fim = e + (passo / comprimento) * (d - e);
    partes.push(...cota(e, 32, fim, 32), escrever((e + fim) / 2, 22, `λ = ${curto(passo)} m`));
  }
  const cabem = tipo === "fechado" ? `${N} quarto${N > 1 ? "s" : ""} de onda` : N > 1 ? `${N} meias ondas` : "meia onda";
  return figura(L, A, `${{ corda: "Corda", aberto: "Tubo aberto", fechado: "Tubo fechado na esquerda" }[tipo]} no harmônico ${N}.`, partes,
    `No comprimento L cabe${N > 1 ? "m" : ""} ${cabem}. ${nos > 1 ? "Os pontos laranja são os nós, onde não há vibração." : "O ponto laranja é o nó, onde não há vibração."}${tipo === "corda" ? "" : " A curva mostra quanto o ar vibra em cada lugar."}`);
}

function doppler({ fonte = 0, observador = 0, movimento = "aproximacao", som = 340 }) {
  const [L, A] = medidas(600, 330, 270);
  const escrever = escritor(L);
  const estreita = L < 400;
  // perto: a fonte vai para o lado do ouvinte; busca: o ouvinte vai para o lado da fonte.
  const perto = movimento === "aproximacao" || movimento === "fonte_atras";
  const busca = movimento === "aproximacao" || movimento === "ouvinte_atras";
  const sentido = perto ? 1 : -1;
  const [maior, cy, ouvinte] = [estreita ? 95 : 130, A / 2, estreita ? 326 : 535];
  const x = perto ? (estreita ? 215 : 330) : (estreita ? 115 : 170);
  const mach = fonte / som;
  const [FONTE, OUVINTE] = ["cor-2", "cor-3"];
  // A frente emitida há mais tempo é a maior, e o seu centro é onde a fonte estava.
  const frentes = [1, 2, 3, 4, 5].map((k) => bola(x - sentido * mach * ((maior * k) / 5), cy, (maior * k) / 5, `traco sem-fundo fino ${ONDA}`));
  return figura(L, A, `Ondas de uma fonte ${fonte ? "em movimento" : "parada"}, com o ouvinte à direita.`, [
    ...frentes, bola(x, cy, 6, `ponto ${FONTE}`), ...(fonte ? seta(x, cy, x + sentido * 46, cy, `curva ${FONTE}`) : []), escrever(x, cy + 26, "fonte"),
    bola(ouvinte, cy, 6, `ponto vazado ${OUVINTE}`), escrever(ouvinte, cy + 26, "ouvinte"), ...(observador ? seta(ouvinte - (busca ? 0 : 20), cy - 24, ouvinte + (busca ? -40 : 20), cy - 24, `curva ${OUVINTE}`) : []),
  ], `Cada círculo azul é uma frente de onda.${fonte ? ` Do lado do ouvinte, elas estão mais ${perto ? "juntas" : "afastadas"}${perto === busca || !observador ? `: o som chega mais ${perto ? "agudo" : "grave"}` : ""}.` : ""}${observador ? ` O ouvinte ${busca ? "vai ao encontro das ondas e recebe mais" : "foge das ondas e recebe menos"} delas por segundo.` : ""}${perto !== busca && fonte && observador ? ` ${fonte === observador ? "Como a velocidade é a mesma, os dois efeitos se cancelam" : `Somando os dois efeitos, o som chega mais ${perto === fonte > observador ? "agudo" : "grave"}`}.` : ""}`);
}

function refracao({ n1, n2, angulo }, { angulo: saida }) {
  const [L, A] = medidas(600, 340);
  const escrever = escritor(L);
  const [cx, cy, r] = [L / 2, A / 2, 145];
  const [s1, c1] = [Math.sin(radianos(angulo)), Math.cos(radianos(angulo))];
  const total = saida === null;
  const [xi, yi] = [cx - r * s1, cy - r * c1];
  const partes = [
    caixa(0, cy, L, A - cy, "sombra"), linha(`M0 ${cy}H${L}`), linha(`M${cx} 12V${A - 12}`, "traco escondido"),
    linha(`M${xi} ${yi}L${cx} ${cy}`, `curva ${PRIMEIRO}`), ...seta(xi, yi, xi + (cx - xi) * 0.55, yi + (cy - yi) * 0.55, `curva ${PRIMEIRO}`),
    escrever(8, cy - 10, `n₁ = ${curto(n1)}`, "start"), escrever(8, cy + 22, `n₂ = ${curto(n2)}`, "start"),
    escrever(cx + 6, A - 10, "normal", "start"),
  ];
  // O valor do ângulo fica dentro dele, se couber; senão, do outro lado da normal.
  const rotular = (graus, vertical, lado, nome) => {
    if (graus <= 0) return [];
    const [de, ate] = vertical > 0 ? (lado < 0 ? [90, 90 + graus] : [90 - graus, 90]) : [270, 270 + graus];
    const texto = `${nome} = ${curto(graus)}°`;
    const dentro = graus >= 50;
    const meio = radianos(graus / 2);
    return [arco(cx, cy, 44, de, ate, vertical > 0 ? PRIMEIRO : SEGUNDO), dentro ? escrever(cx + lado * 62 * Math.sin(meio), cy - vertical * 62 * Math.cos(meio) + (vertical > 0 ? 0 : 12), texto, lado < 0 ? "end" : "start")
      : escrever(cx - lado * 12, cy - vertical * 60 + (vertical > 0 ? 0 : 10), texto, lado < 0 ? "start" : "end")];
  };
  if (total) {
    partes.push(...seta(cx, cy, cx + r * s1, cy - r * c1, `curva ${PRIMEIRO}`), arco(cx, cy, 44, 90 - angulo, 90 + angulo, PRIMEIRO), escrever(cx, 24, `θ₁ = ${curto(angulo)}° de cada lado`), escrever(cx + 10, cy + 60, "a luz não passa", "start"));
    return figura(L, A, `Reflexão total com ângulo de ${curto(angulo)}°.`, partes, "Reflexão total: toda a luz volta para o meio 1, com o mesmo ângulo de chegada.");
  }
  const [s2, c2] = [Math.sin(radianos(saida)), Math.cos(radianos(saida))];
  partes.push(...seta(cx, cy, cx + r * s2, cy + r * c2, `curva ${SEGUNDO}`), ...rotular(angulo, 1, -1, "θ₁"), ...rotular(saida, -1, 1, "θ₂"));
  const desvio = angulo === 0 || n1 === n2 ? "O raio não desvia." : saida < angulo ? "Ao entrar no meio 2, o raio se aproxima da normal." : "Ao entrar no meio 2, o raio se afasta da normal.";
  return figura(L, A, `O raio chega a ${curto(angulo)}° da normal e sai a ${curto(saida)}°.`, partes, desvio);
}

/* ---------- espelhos e lentes ---------- */

// A conta é a mesma nos dois; na lente a luz atravessa (lado 1), e no espelho ela volta (lado -1).
export function raiosPrincipais(lente, { foco, objeto, imagem, aumento }) {
  const lado = lente ? 1 : -1;
  return {
    objeto: [-objeto, 1], imagem: [lado * imagem, aumento], focos: lente ? [foco, -foco] : [-foco],
    // Alturas dos dois raios depois do vidro, em função da distância s até ele: s negativo é o prolongamento.
    raios: [(s) => 1 - s / foco, (s) => -s / objeto], lado,
  };
}

function desenharOptica(lente, valores) {
  const { foco, imagem, aumento } = valores;
  const g = raiosPrincipais(lente, valores);
  const [L, A] = medidas(600, 320, 290);
  const escrever = escritor(L);
  const lugares = [g.objeto[0], g.imagem[0], ...g.focos, 0];
  const [de, ate] = [Math.min(...lugares), Math.max(...lugares)];
  const vao = ate - de;
  const escala = (L - 90) / (vao * 1.12);
  const px = (x) => 45 + (x - de + vao * 0.06) * escala;
  const alto = (A / 2 - 42) / Math.max(1, Math.abs(aumento));
  const [cy, meia] = [A / 2, A / 2 - 28];
  const py = (y) => cy - y * alto;
  const x0 = px(0);
  // Até onde o raio vai sem sair do quadro.
  const limite = (raio) => {
    const borda = g.lado > 0 ? (L - 8 - x0) / escala : (x0 - 8) / escala;
    const inclinacao = raio(1) - raio(0);
    const alvo = (inclinacao > 0 ? 1 : -1) * ((A / 2 - 8) / alto);
    return inclinacao ? Math.min(borda, Math.max(0, (alvo - raio(0)) / inclinacao)) : borda;
  };
  const [xo, yo] = [px(g.objeto[0]), py(1)];
  const [xi, yi] = [px(g.imagem[0]), py(aumento)];
  const partes = [linha(`M8 ${cy}H${L - 8}`, "eixo")];
  g.raios.forEach((raio) => {
    const y0 = py(raio(0));
    const fim = limite(raio);
    partes.push(linha(`M${xo} ${yo}L${x0} ${y0}`, "traco fino"), ...seta(x0, y0, x0 + g.lado * fim * escala, py(raio(fim)), "traco fino"));
    if (imagem < 0) partes.push(linha(`M${x0} ${y0}L${xi} ${yi}`, "traco escondido"));
  });
  // Convergente ou côncavo: as pontas da lente apontam para fora, e as do espelho se curvam para o objeto.
  if (lente) {
    const p = foco > 0 ? 9 : -9;
    partes.push(linha(`M${x0} ${cy - meia}V${cy + meia}M${x0 - 8} ${cy - meia + p}L${x0} ${cy - meia}L${x0 + 8} ${cy - meia + p}M${x0 - 8} ${cy + meia - p}L${x0} ${cy + meia}L${x0 + 8} ${cy + meia - p}`, "traco sem-fundo"));
  } else {
    const p = foco > 0 ? -10 : 10;
    partes.push(linha(`M${x0 + p} ${cy - meia - 8}Q${x0} ${cy - meia + 4} ${x0} ${cy - meia + 18}V${cy + meia - 18}Q${x0} ${cy + meia - 4} ${x0 + p} ${cy + meia + 8}`, "traco sem-fundo"),
      linha(espalhar(cy - meia + 20, cy + meia - 20, 14, (y) => `M${x0} ${y}l7 -7`).join(""), "traco fino"));
  }
  partes.push(...seta(xo, cy, xo, yo, `curva ${PRIMEIRO}`), ...seta(xi, cy, xi, yi, `curva ${imagem > 0 ? "" : "segunda "}${SEGUNDO}`));
  const ocupados = [];
  const semCobrir = (x, y, texto) => {
    const largura = texto.length * 8.2;
    const centro = Math.max(largura / 2 + 5, Math.min(L - 5 - largura / 2, x));
    const quadroDoTexto = [centro - largura / 2, y - 13, centro + largura / 2, y + 3];
    if (ocupados.some((o) => quadroDoTexto[0] < o[2] && quadroDoTexto[2] > o[0] && quadroDoTexto[1] < o[3] && quadroDoTexto[3] > o[1])) return [];
    ocupados.push(quadroDoTexto);
    return [escrever(x, y, texto)];
  };
  partes.push(...semCobrir(xo, yo - 9, "objeto"));
  const nomeDaImagem = semCobrir(xi, aumento > 0 ? yi - 9 : cy - 9, "imagem");
  partes.push(...(nomeDaImagem.length ? nomeDaImagem : semCobrir(xi, aumento > 0 ? cy + 38 : yi + 19, "imagem")));
  g.focos.forEach((f, i) => { partes.push(bola(px(f), cy, 3.5), ...semCobrir(px(f), cy + 19, lente ? (i ? "F'" : "F") : "F")); });
  const tipo = lente ? (foco > 0 ? "Lente convergente" : "Lente divergente") : foco > 0 ? "Espelho côncavo" : "Espelho convexo";
  const onde = imagem > 0 ? "A imagem, em laranja, se forma no encontro dos raios: é real." : "Os raios se afastam, e a imagem, em laranja tracejado, fica no encontro dos prolongamentos: é virtual.";
  return [quadro(L, A, `${tipo}, com o objeto a ${curto(valores.objeto)} cm e a imagem ${imagem > 0 ? "real" : "virtual"} a ${curto(Math.abs(imagem))} cm.`, ...partes.filter((p) => p.tagName !== "text"), ...partes.filter((p) => p.tagName === "text")),
    `${tipo}. ${onde} As distâncias estão em escala; as alturas, em outra.`];
}

function espelhosELentes(_, valores) {
  const razao = [valores.foco, valores.objeto, valores.imagem].map(Math.abs);
  if (Math.max(...razao) / Math.min(...razao) > 40) return undefined;
  const moldura = criar("div", "");
  const legenda = criar("figcaption", "");
  legenda.setAttribute("aria-live", "polite");
  const botoes = [["Lente", true], ["Espelho", false]].map(([nome, lente]) => {
    const botao = criar("button", "", nome);
    botao.type = "button";
    botao.addEventListener("click", () => mostrar(lente));
    return [botao, lente];
  });
  function mostrar(escolhida) {
    const [imagem, texto] = desenharOptica(escolhida, valores);
    moldura.replaceChildren(imagem);
    legenda.replaceChildren(texto);
    botoes.forEach(([botao, lente]) => botao.setAttribute("aria-pressed", String(lente === escolhida)));
  }
  mostrar(true);
  return criar("figure", "grafico", moldura, criar("div", "botoes", ...botoes.map(([botao]) => botao)), legenda);
}

function maquina({ t_quente: quente, t_fria: fria }, { calor_quente: q1, calor_frio: q2, trabalho: w, rendimento }) {
  const [L, A] = medidas(600, 360);
  const escrever = escritor(L);
  const cx = L * 0.4;
  const largura = (q) => Math.max(1.5, (46 * q) / q1);
  return figura(L, A, `Máquina térmica: recebe ${curto(q1)} J, realiza ${curto(w)} J de trabalho e rejeita ${curto(q2)} J.`, [
    caixa(cx - 95, 14, 190, 46, `traco cheio ${QUENTE}`), escrever(cx, 42, `Fonte quente${quente ? `: ${curto(quente)} K` : ""}`),
    caixa(cx - 95, 300, 190, 46, `traco cheio ${FRIO}`), escrever(cx, 328, `Fonte fria${fria ? `: ${curto(fria)} K` : ""}`),
    fluxo(cx, 61, cx, 136, largura(q1), QUENTE), fluxo(cx, 224, cx, 299, largura(q2), FRIO), fluxo(cx + 43, 180, cx + 128, 180, largura(w)),
    bola(cx, 180, 42, "traco cheio"), escrever(cx, 185, "máquina"),
    escrever(cx + 42, 102, `Q₁ = ${curto(q1)} J`, "start"), escrever(cx + 42, 262, `Q₂ = ${curto(q2)} J`, "start"),
    escrever(cx + 90, 180 - largura(w) / 2 - 16, `τ = ${curto(w)} J`),
  ], `A largura de cada seta segue a energia: Q₁, em vermelho, se divide no trabalho τ e em Q₂, em azul. De cada 100 J recebidos, ${curto(rendimento * 100)} J viram trabalho.`);
}

function niveis(_, { nivel }) {
  return barras([["Conversa", 60], ["Trânsito", 80], ["Show", 110], ["Este som", nivel]].map(([nome, valor]) => ({ nome, valor, texto: `${curto(valor)} dB`, cor: valor > 85 ? 5 : 1 })),
    "Comparação de níveis sonoros", "Em vermelho, os sons acima de 85 dB, que por muito tempo podem prejudicar a audição. Os três primeiros valores são aproximados.");
}

// Desenhos próprios em SVG, abaixo do resultado: (corpo, valores) => figure.
export const DESENHOS = {
  "soma-de-vetores": somaDeVetores,
  "decomposicao-de-vetor": decomposicao,
  bloco,
  colisao,
  alavanca,
  "prensa-hidraulica": prensa,
  trabalho,
  "movimento-circular": ({ raio }, { velocidade, aceleracao }) => giro(telaEstreita() ? [360, 300, 105] : [600, 330, 125], [`v = ${curto(velocidade)} m/s`, `a = ${curto(aceleracao)} m/s²`, `R = ${curto(raio)} m`], "A velocidade é tangente ao círculo, e a aceleração aponta para o centro. O tamanho das setas é só ilustrativo.", ACELERACAO),
  "energia-mecanica": energiaMecanica,
  "leis-de-kepler": orbitas,
  resistores,
  "associacao-de-capacitores": capacitores,
  "lei-de-coulomb": cargas,
  "cordas-e-tubos": harmonico,
  "efeito-doppler": doppler,
  refracao,
  "espelhos-e-lentes": espelhosELentes,
  "nivel-sonoro": niveis,
  "maquina-termica": maquina,
};

/* ---------- desenhos com letras ---------- */

const generico = (A, descricao, partes, legenda) => {
  const f = figura(300, A, descricao, partes, legenda);
  f.className = "grafico generico";
  return f;
};
const escrever = escritor(300);
// O campo que entra na tela é desenhado com ×, a parte de trás de uma flecha.
const campoEntrando = () => [30, 75, 225, 270].flatMap((x) => [25, 70, 115].map((y) => linha(`M${x - 5} ${y - 5}l10 10m0 -10l-10 10`, `traco fino ${CAMPO}`)));

const GENERICOS_DE_FORCA_MAGNETICA = {
  carga: () => generico(150, "Carga positiva para a direita, campo entrando na tela e força para cima.", [
    ...campoEntrando(), bola(120, 95, 11, "traco cheio"), escrever(120, 100, "+"), ...seta(133, 95, 195, 95, `curva ${MOVIMENTO}`), ...seta(120, 82, 120, 28, `curva ${FORCA}`),
    escrever(190, 85, "v"), escrever(136, 38, "F"), escrever(250, 52, "B"),
  ], "O × verde mostra o campo B entrando na tela. A força é perpendicular a v e a B; se a carga fosse negativa, seria para baixo."),
  fio: () => generico(150, "Fio com corrente para a direita, campo entrando na tela e força para cima.", [
    ...campoEntrando(), linha("M14 97H286", "curva"), ...seta(60, 97, 118, 97, `curva ${CORRENTE}`), ...seta(150, 95, 150, 32, `curva ${FORCA}`), escrever(108, 86, "i"), escrever(166, 42, "F"), escrever(250, 52, "B"),
  ], "O × verde mostra o campo B entrando na tela. A força é perpendicular ao fio e ao campo."),
};

function molaDeitada(x1, x2, y) {
  const passo = (x2 - x1 - 20) / 8;
  return linha(`M${x1} ${y}h10${Array.from({ length: 8 }, (_, i) => `l${passo / 2} ${i % 2 ? 10 : -10}l${passo / 2} ${i % 2 ? -10 : 10}`).join("")}h10`, "traco sem-fundo");
}

// Desenhos com letras, mostrados antes da conta: (modo) => figure com a classe "grafico generico".
export const GENERICOS = {
  "forca-centripeta": () => {
    const f = giro([300, 210, 72], ["v", "Fc", "R"], "A força centrípeta Fc aponta para o centro; a velocidade v é tangente ao círculo.", FORCA);
    f.className = "grafico generico";
    return f;
  },
  "pressao-hidrostatica": () => generico(150, "Recipiente com líquido: a profundidade h vai da superfície ao ponto.", [
    caixa(60, 40, 180, 95, "sombra"), linha("M60 18V135H240V18", "traco sem-fundo"), linha("M60 40H240"),
    bola(170, 108, 5, `ponto ${FORCA}`), escrever(186, 113, "p", "start"), ...cota(130, 41, 130, 108), linha("M122 108H164", "traco escondido"), escrever(118, 80, "h", "end"),
  ], "h é a profundidade: da superfície até o ponto. O formato do recipiente não importa."),
  empuxo: () => generico(190, "Corpo mergulhado: empuxo para cima e peso para baixo.", [
    caixa(60, 45, 180, 130, "sombra"), linha("M60 22V175H240V22", "traco sem-fundo"), linha("M60 45H240"),
    caixa(128, 85, 44, 44, "traco cheio"), ...seta(150, 84, 150, 28, `curva ${FORCA}`), ...seta(150, 130, 150, 168, `curva ${PESO}`), escrever(162, 38, "E", "start"), escrever(162, 160, "P", "start"), escrever(150, 112, "V"),
  ], "O empuxo E aponta para cima, contra o peso P. Se E for maior que P, o corpo sobe."),
  gravitacao: () => generico(140, "Dois corpos que se atraem, com a distância medida entre os centros.", [
    bola(65, 55, 34, "traco cheio"), bola(240, 55, 15, "traco cheio"), escrever(65, 60, "M"), escrever(240, 60, "m"),
    ...seta(100, 55, 143, 55, `curva ${FORCA}`), ...seta(224, 55, 181, 55, `curva ${FORCA}`), escrever(121, 42, "F"), escrever(202, 42, "F"),
    linha("M65 90V118M240 71V118", "traco escondido"), ...cota(65, 114, 240, 114), escrever(152, 132, "d"),
  ], "Cada corpo puxa o outro com a mesma força F. A distância d é medida entre os centros."),
  "campo-eletrico": () => generico(160, "Campo que sai da carga positiva e entra na negativa.", [
    ...[[80, "+", 1, POSITIVA], [220, "−", -1, NEGATIVA]].flatMap(([x, sinal, sentido, cor]) => [
      ...[0, 45, 90, 135, 180, 225, 270, 315].flatMap((g) => {
        const [c, s] = [Math.cos(radianos(g)), Math.sin(radianos(g))];
        const [perto, longe] = [[x + 18 * c, 78 + 18 * s], [x + 58 * c, 78 + 58 * s]];
        return sentido > 0 ? seta(...perto, ...longe, `traco ${cor}`) : seta(...longe, ...perto, `traco ${cor}`);
      }), bola(x, 78, 14, `traco cheio ${cor}`), escrever(x, 83, sinal)]),
  ], "O campo aponta para fora da carga positiva e para dentro da negativa."),
  "campo-de-um-fio": () => generico(190, "Fio visto de frente, com a corrente saindo da tela e o campo em círculos no sentido anti-horário.", [
    ...[34, 58, 82].flatMap((r) => [bola(150, 95, r, `traco sem-fundo fino ${CAMPO}`), ...seta(150 + 7, 95 - r, 150 - 8, 95 - r, `traco ${CAMPO}`), ...seta(150 - 7, 95 + r, 150 + 8, 95 + r, `traco ${CAMPO}`)]),
    bola(150, 95, 10, `traco cheio ${CORRENTE}`), bola(150, 95, 3, `ponto ${CORRENTE}`), escrever(166, 90, "i", "start"), escrever(244, 60, "B"),
  ], "A corrente i sai da tela em direção a você. O campo B gira em volta do fio, no sentido da regra da mão direita."),
  "forca-magnetica-carga": GENERICOS_DE_FORCA_MAGNETICA.carga,
  "forca-magnetica-fio": GENERICOS_DE_FORCA_MAGNETICA.fio,
  transformador: () => generico(160, "Núcleo de ferro com o enrolamento primário à esquerda e o secundário à direita.", [
    linha("M85 15H215V145H85ZM115 42H185V118H115Z", "traco nucleo"),
    linha(Array.from({ length: 7 }, (_, i) => `M80 ${52 + i * 9}L120 ${48 + i * 9}`).join(""), `traco ${PRIMEIRO}`), linha(Array.from({ length: 4 }, (_, i) => `M180 ${66 + i * 9}L220 ${62 + i * 9}`).join(""), `traco ${SEGUNDO}`),
    linha("M80 52H50M80 106H50", `traco ${PRIMEIRO}`), linha("M220 62H250M220 93H250", `traco ${SEGUNDO}`), escrever(44, 84, "U₁", "end"), escrever(256, 82, "U₂", "start"), escrever(100, 137, "N₁"), escrever(200, 137, "N₂"),
  ], "Em azul, o primário; em laranja, o secundário. O lado com mais espiras (N) tem a maior tensão (U)."),
  resistividade: () => generico(130, "Fio de comprimento L e seção de área A.", [
    linha("M50 35H240A12 24 0 0 1 240 83H50", "traco cheio"), svg("ellipse", { cx: 50, cy: 59, rx: 12, ry: 24, class: `traco fatia ${DESTAQUE}` }),
    escrever(50, 64, "A"), ...cota(50, 102, 246, 102), escrever(148, 122, "L"), escrever(150, 64, "ρ"),
  ], "L é o comprimento do fio, A é a área do corte, em laranja, e ρ depende do material."),
  dilatacao: () => generico(140, "Barra antes e depois de aquecida, com o aumento ΔL.", [
    caixa(30, 28, 200, 22), caixa(30, 72, 200, 22), caixa(230, 72, 34, 22, `barra ${DESTAQUE}`), linha("M230 20V110M264 66V110", "traco escondido"),
    escrever(130, 20, "L₀"), ...cota(230, 108, 264, 108), escrever(247, 130, "ΔL"), escrever(130, 116, "depois de esquentar"),
  ], "A parte laranja é o aumento ΔL, desenhado bem maior do que o real."),
  "conducao-de-calor": () => generico(150, "Parede de espessura e entre o lado quente e o lado frio.", [
    caixa(115, 16, 70, 96), linha("M115 16V112", `curva ${QUENTE}`), linha("M185 16V112", `curva ${FRIO}`), fluxo(66, 64, 234, 64, 22), escrever(50, 34, "quente"), escrever(248, 34, "frio"), escrever(210, 96, "Φ"), escrever(150, 34, "A"),
    ...cota(115, 126, 185, 126), escrever(150, 146, "e"),
  ], "O fluxo Φ vai do lado quente, em vermelho, para o frio, em azul. ΔT é a diferença entre as temperaturas."),
  "primeira-lei-termodinamica": () => generico(170, "Gás em um cilindro: recebe calor Q, empurra o êmbolo e realiza trabalho.", [
    caixa(60, 25, 105, 80, "sombra"), linha("M220 25H60V105H220", "traco sem-fundo"), caixa(165, 27, 12, 76), linha("M177 65H206"),
    ...seta(206, 65, 262, 65, "curva"), escrever(240, 52, "τ"), ...seta(112, 152, 112, 109, `curva ${QUENTE}`), escrever(126, 142, "Q", "start"), escrever(112, 70, "ΔU"),
  ], "O calor Q entra no gás. Uma parte vira trabalho τ, ao empurrar o êmbolo; o resto fica como energia interna ΔU."),
  "periodo-de-oscilacao": (modo) => (modo === "mola" ? generico(110, "Corpo de massa m preso a uma mola de constante k.", [
    linha("M24 20V88H280"), molaDeitada(24, 180, 64), caixa(180, 40, 48, 47), escrever(204, 69, "m"), escrever(102, 42, "k"), ...cota(182, 24, 268, 24, MOVIMENTO),
  ], "O corpo vai e volta. T é o tempo de uma ida e uma volta.") : generico(170, "Pêndulo de comprimento L.", [
    linha("M100 16H200"), linha("M150 16V142", "traco escondido"), linha("M150 16L102 134M150 16L198 134", "traco escondido"), linha("M150 16L198 134"), bola(198, 134, 10), bola(102, 134, 9, "contorno"),
    escrever(188, 74, "L", "start"), arcoDoPendulo(),
  ], "O pêndulo vai de um lado ao outro e volta. T é o tempo de uma ida e uma volta.")),
};

function arcoDoPendulo() {
  const r = Math.hypot(48, 118);
  return linha(`M102 134A${r} ${r} 0 0 0 198 134`, `traco escondido ${MOVIMENTO}`);
}
