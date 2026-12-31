// Ciclo trigonométrico que o aluno gira com o dedo, o mouse ou o teclado. O desenho começa no ângulo da conta.
import { curto } from "./desenhos.js";
import { montarFormula } from "./formula.js";
import { criar, quadro, svg, telaEstreita } from "./svg.js";

const SENOS = { 0: "0", 30: "1 / 2", 45: "√2 / 2", 60: "√3 / 2", 90: "1" };
const TANGENTES = { 0: "0", 30: "√3 / 3", 45: "1", 60: "√3" };
const radianos = (graus) => (graus * Math.PI) / 180;
const comSinal = (texto, valor) => (valor < -1e-9 ? `-${texto}` : texto);

// Seno, cosseno e tangente: { valor, exato }. exato só existe nos ângulos notáveis; em 90° e 270° não há tangente.
export function valoresDe(graus) {
  const g = ((graus % 360) + 360) % 360;
  // Ângulo do 1º quadrante com os mesmos valores, sem o sinal.
  const reducao = g <= 90 ? g : g <= 180 ? 180 - g : g <= 270 ? g - 180 : 360 - g;
  const limpar = (v) => (Math.abs(v) < 1e-12 ? 0 : v);
  const [seno, cosseno] = [limpar(Math.sin(radianos(g))), limpar(Math.cos(radianos(g)))];
  const tangente = cosseno === 0 ? undefined : limpar(seno / cosseno);
  const exato = (tabela, angulo, valor) => (tabela[angulo] === undefined ? undefined : comSinal(tabela[angulo], valor));
  return {
    seno: { valor: seno, exato: exato(SENOS, reducao, seno) },
    cosseno: { valor: cosseno, exato: exato(SENOS, 90 - reducao, cosseno) },
    tangente: tangente === undefined ? undefined : { valor: tangente, exato: exato(TANGENTES, reducao, tangente) },
  };
}

// "sen θ = 1 / 2 = 0,5", com ≈ quando o decimal é arredondado.
export function escreverValor(nome, dado) {
  if (!dado) return `${nome} θ não existe`;
  const decimal = curto(dado.valor);
  const igual = Math.abs(Number(decimal.replace(",", ".").replace("−", "-")) - dado.valor) < 1e-9 ? "=" : "≈";
  const repetido = dado.exato?.replace("-", "−") === decimal;
  return dado.exato && !repetido ? `${nome} θ = ${dado.exato} ${igual} ${decimal}` : `${nome} θ ${igual} ${decimal}`;
}

export function desenharCiclo(_, { principal }) {
  const [L, A, R] = telaEstreita() ? [360, 320, 105] : [600, 380, 135];
  const [cx, cy] = [L / 2, A / 2];
  const r = R * 0.2;

  function partes(graus) {
    const { seno: { valor: seno }, cosseno: { valor: cosseno } } = valoresDe(graus);
    const [x, y] = [cx + R * cosseno, cy - R * seno];
    const angulo = radianos(graus);
    // O valor do ângulo fica perto do começo do arco, no lado em que não estão os nomes "sen" e "cos" de cada quadrante.
    const meio = graus <= 90 ? Math.min(angulo / 2, Math.PI / 9) : graus <= 180 ? -Math.PI / 7 : graus <= 270 ? Math.PI / 9 : Math.PI / 3;
    const longe = r * 1.9 + 8;
    const [direita, acima] = [cosseno >= 0 ? 1 : -1, seno >= 0 ? 1 : -1];
    return [
      svg("circle", { cx, cy, r: R, class: "contorno" }),
      svg("path", { d: `M${cx - R - 24} ${cy}H${cx + R + 24}M${cx} ${cy - R - 24}V${cy + R + 24}`, class: "eixo" }),
      svg("path", { d: `M${x} ${y}V${cy}`, class: "traco escondido cor-2" }), svg("path", { d: `M${x} ${y}H${cx}`, class: "traco escondido cor-1" }),
      // As partes grossas dos eixos são o cosseno (deitado, em azul) e o seno (em pé, em laranja).
      svg("path", { d: `M${cx} ${cy}H${x}`, class: "solucao cor-1" }), svg("path", { d: `M${cx} ${cy}V${y}`, class: "solucao cor-2" }),
      svg("path", { d: `M${cx} ${cy}L${x} ${y}`, class: "traco" }),
      ...(graus ? [svg("path", { d: `M${cx + r} ${cy}A${r} ${r} 0 ${graus > 180 ? 1 : 0} 0 ${cx + r * Math.cos(angulo)} ${cy - r * Math.sin(angulo)}`, class: "traco" }),
        svg("text", { x: cx + longe * Math.cos(meio), y: cy - longe * Math.sin(meio) + 5 }, `${curto(graus)}°`)] : []),
      ...(Math.abs(cosseno) > 0.15 ? [svg("text", { x: (cx + x) / 2, y: cy + (acima > 0 ? 22 : -12) }, "cos")] : []),
      ...(Math.abs(seno) > 0.15 ? [svg("text", { x: cx - direita * 22, y: (cy + y) / 2 + 5 }, "sen")] : []),
      // Uma área maior que o ponto, para o dedo acertar.
      svg("circle", { cx: x, cy: y, r: 20, class: "alca" }),
      svg("circle", { cx: x, cy: y, r: 6.5, class: "ponto" }),
      svg("text", { x: x + direita * 27, y: y - acima * 20 + (acima < 0 ? 10 : 0), class: "nome" }, "P"),
    ];
  }

  const imagem = quadro(L, A, "");
  imagem.classList.add("giravel");
  const controle = Object.assign(criar("input"), { type: "range", min: 0, max: 360, step: 1 });
  controle.setAttribute("aria-label", "Ângulo θ, em graus");
  const legenda = criar("figcaption", "");
  function girar(graus) {
    const v = valoresDe(graus);
    const textos = [escreverValor("sen", v.seno), escreverValor("cos", v.cosseno), escreverValor("tg", v.tangente)];
    imagem.replaceChildren(...partes(graus));
    imagem.setAttribute("aria-label", `Ciclo trigonométrico com o ângulo de ${curto(graus)}°. ${textos.join("; ")}.`);
    controle.setAttribute("aria-valuetext", `${curto(graus)} graus`);
    legenda.replaceChildren(
      criar("p", "", "Gire o ponto P: arraste no desenho ou use a barra. O cosseno é a distância na horizontal, em azul; o seno, na vertical, em laranja."),
      ...textos.map((t) => criar("p", "valor-do-ciclo", ...montarFormula(t))));
  }
  controle.addEventListener("input", () => girar(Number(controle.value)));

  // Arrastar com o dedo ou o mouse. O ângulo encaixa nos notáveis quando passa perto deles.
  function seguir(e) {
    const caixa = imagem.getBoundingClientRect();
    const [dx, dy] = [((e.clientX - caixa.left) / caixa.width) * L - cx, cy - ((e.clientY - caixa.top) / caixa.height) * A];
    let graus = Math.round(((Math.atan2(dy, dx) * 180) / Math.PI + 360) % 360) % 360;
    const notavel = [0, 30, 45, 60, 90, 120, 135, 150, 180, 210, 225, 240, 270, 300, 315, 330, 360].find((n) => Math.abs(n - graus) <= 2);
    graus = (notavel ?? graus) % 360;
    controle.value = graus;
    girar(graus);
  }
  imagem.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    imagem.setPointerCapture(e.pointerId);
    seguir(e);
  });
  imagem.addEventListener("pointermove", (e) => { if (imagem.hasPointerCapture(e.pointerId)) seguir(e); });

  controle.value = principal;
  girar(principal);
  return criar("figure", "grafico", imagem, controle, legenda);
}
