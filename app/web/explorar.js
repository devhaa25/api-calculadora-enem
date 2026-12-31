// Painel "E se…?": controles que mudam os valores da conta e refazem a resposta e o desenho na hora.
import { escreverNumero } from "./numeros.js";

// Por rota: campo → [menor, maior, passo]. Só aparecem os campos que o aluno preencheu; o valor procurado continua procurado.
// Se o valor digitado passar da faixa, ela cresce até ele.
export const FAIXAS = {
  "primeiro-grau": { a: [-5, 5, 0.5], b: [-10, 10, 0.5] },
  "segundo-grau": { a: [-5, 5, 0.5], b: [-10, 10, 0.5], c: [-10, 10, 0.5] },
  "inequacao-primeiro-grau": { a: [-5, 5, 0.5], b: [-10, 10, 0.5] },
  "inequacao-segundo-grau": { a: [-5, 5, 0.5], b: [-10, 10, 0.5], c: [-10, 10, 0.5] },
  "equacao-modular": { a: [-5, 5, 0.5], b: [-10, 10, 0.5], c: [-5, 15, 0.5] },
  "funcao-racional": { a: [-5, 5, 0.5], b: [-10, 10, 0.5], c: [-5, 5, 0.5], d: [-10, 10, 0.5] },
  "funcao-trigonometrica": { a: [-5, 5, 0.5], b: [-5, 5, 0.5], c: [0.5, 5, 0.5], d: [-3, 3, 0.5] },
  "lei-dos-cossenos": { a: [1, 20, 0.5], b: [1, 20, 0.5], angulo_c: [10, 170, 5] },
  "setor-circular": { raio: [1, 20, 0.5], angulo: [5, 360, 5] },
  conicas: { a: [1, 10, 0.5], b: [1, 10, 0.5], p: [-10, 10, 0.5] },
  "forma-trigonometrica": { a: [-10, 10, 0.5], b: [-10, 10, 0.5] },
  "numeros-complexos": { a: [-10, 10, 1], b: [-10, 10, 1], c: [-10, 10, 1], d: [-10, 10, 1] },
  "soma-de-vetores": { a: [1, 10, 0.5], b: [1, 10, 0.5], angulo: [0, 180, 5] },
  "decomposicao-de-vetor": { modulo: [1, 20, 1], angulo: [0, 90, 5] },
  "encontro-de-moveis": { v1: [-30, 30, 1], s2: [0, 500, 10], v2: [-30, 30, 1] },
  muv: { v0: [-30, 30, 1], a: [-10, 10, 0.5], t: [0.5, 20, 0.5] },
  lancamento: { v0: [1, 50, 1], angulo: [0, 90, 5], altura: [0, 50, 1] },
  bloco: { massa: [0.5, 20, 0.5], angulo: [0, 80, 5], forca: [-100, 100, 5], atrito: [0, 1, 0.05] },
  colisao: { m1: [0.5, 10, 0.5], v1: [0, 20, 1], m2: [0.5, 10, 0.5], v2: [-20, 10, 1], restituicao: [0, 1, 0.1] },
  alavanca: { f1: [50, 1000, 50], d1: [0.5, 5, 0.5], d2: [0.5, 5, 0.5] },
  trabalho: { forca: [1, 50, 1], deslocamento: [1, 20, 1], angulo: [0, 180, 5] },
  "lei-de-ohm": { tensao: [1, 220, 1], resistencia: [1, 100, 1] },
  "periodo-de-oscilacao": { comprimento: [0.1, 10, 0.1], massa: [0.5, 20, 0.5], constante: [1, 200, 1] },
  "cordas-e-tubos": { harmonico: [1, 9, 1], comprimento: [0.2, 3, 0.1] },
  "efeito-doppler": { fonte: [0, 300, 10], observador: [0, 300, 10] },
  refracao: { n1: [1, 2.5, 0.05], n2: [1, 2.5, 0.05], angulo: [0, 85, 5] },
  "espelhos-e-lentes": { foco: [-50, 50, 5], objeto: [5, 100, 5] },
  gases: { v2: [1, 20, 0.5], t2: [100, 1000, 25] },
  "maquina-termica": { calor_frio: [50, 950, 50], t_quente: [300, 1000, 25], t_fria: [100, 600, 25] },
  solubilidade: { coeficiente: [5, 200, 5], agua: [50, 500, 25], soluto: [5, 300, 5] },
  diluicao: { c1: [0.5, 10, 0.5], v1: [50, 500, 50], v2: [100, 1000, 50] },
  "energia-de-ativacao": { reagentes: [10, 80, 5], complexo: [120, 250, 5], produtos: [5, 100, 5], com_catalisador: [85, 145, 5] },
  "meia-vida": { inicial: [10, 200, 10], tempo: [1, 50, 1], meia_vida: [1, 20, 1] },
  "hardy-weinberg": { p: [0, 1, 0.05], q: [0, 1, 0.05], recessivos: [0, 1, 0.01] },
  pcr: { iniciais: [1, 10, 1], ciclos: [1, 30, 1] },
  chargaff: { porcentagem: [0, 50, 1] },
  "ligacao-genica": { taxa: [0, 50, 1] },
};

// O painel fica aberto de um cálculo para o outro, se o aluno abriu.
let aberto = false;

function criar(tag, propriedades = {}, ...filhos) {
  const el = Object.assign(document.createElement(tag), propriedades);
  el.append(...filhos);
  return el;
}

// Evita 0,30000000000000004, que o passo decimal pode deixar.
const limpar = (valor) => Number(valor.toPrecision(10));

// corpo: o que foi enviado à API; simbolos: { campo: letra }; mudar(campo, valor) é chamada a cada movimento.
// Devolve undefined quando não há o que explorar.
export function criarPainel(rota, corpo, simbolos, mudar) {
  const campos = Object.entries(FAIXAS[rota] ?? {}).filter(([nome]) => typeof corpo[nome] === "number");
  if (!campos.length) return undefined;
  const linhas = campos.map(([nome, [menor, maior, passo]]) => {
    const valor = corpo[nome];
    const controle = criar("input", { type: "range" });
    const numero = criar("output", {}, escreverNumero(valor));
    // A ordem importa: o navegador ajusta o valor à faixa e ao passo que existem naquele momento.
    controle.min = Math.min(menor, valor);
    controle.max = Math.max(maior, valor);
    controle.step = Number.isInteger(limpar((valor - controle.min) / passo)) ? passo : "any";
    controle.value = valor;
    controle.addEventListener("input", () => {
      const novo = controle.step === "any" ? limpar(Math.round(controle.value / passo) * passo) : limpar(Number(controle.value));
      numero.textContent = escreverNumero(novo);
      mudar(nome, novo);
    });
    return criar("label", { className: "controle" }, criar("span", {}, criar("strong", {}, simbolos[nome]), " = ", numero), controle);
  });
  const el = criar("details", { className: "explorar", open: aberto }, criar("summary", {}, "E se…? Mude os valores e veja o que acontece"), ...linhas);
  el.addEventListener("toggle", () => { aberto = el.open; });
  return el;
}
