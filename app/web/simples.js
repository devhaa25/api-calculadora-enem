import { INICIO, mostrar, pressionar } from "./expressao.js";

const $ = (id) => document.getElementById(id);
const janela = $("simples");
const teclas = $("simples-teclas");
const modos = janela.querySelector(".simples-modos");
let estado = INICIO;

const DO_TECLADO = {
  ".": ",", "-": "−", "*": "×", "/": "÷",
  Enter: "=", Backspace: "apagar", Delete: "limpar",
};
// Só no modo científico.
const DAS_FUNCOES = {
  "^": "^", "!": "!", "|": "|", "²": "²",
  s: "sen", c: "cos", t: "tg", l: "log", n: "ln", r: "√", p: "π", e: "e", a: "Ans",
};

/* ---------- modo e unidade dos ângulos, lembrados no navegador ---------- */

const PADROES = { modo: "padrao", angulo: "graus" };

function lembrar(nome, valor) {
  try {
    if (valor) localStorage.setItem(`calculadora-${nome}`, valor);
    return localStorage.getItem(`calculadora-${nome}`);
  } catch {
    return null; // Sem armazenamento, a escolha vale só até a página ser fechada.
  }
}

const escolhas = {};

function escolher(nome, valor) {
  const botoes = [...$(`simples-${nome}`).children];
  escolhas[nome] = botoes.some((b) => b.value === valor) ? valor : PADROES[nome];
  for (const botao of botoes) botao.setAttribute("aria-pressed", botao.value === escolhas[nome]);
  const cientifica = escolhas.modo === "cientifica";
  janela.classList.toggle("cientifica", cientifica);
  for (const id of ["simples-angulo", "simples-funcoes", "simples-atalhos"]) $(id).hidden = !cientifica;
}

function usar(tecla) {
  estado = pressionar(estado, tecla, { graus: escolhas.angulo === "graus" });
  const { conta, resultado, erro } = mostrar(estado);
  $("simples-conta").textContent = conta;
  $("simples-resultado").textContent = erro || resultado;
  $("simples-resultado").classList.toggle("erro", Boolean(erro));
}

for (const nome of ["modo", "angulo"]) escolher(nome, lembrar(nome));

modos.addEventListener("click", (evento) => {
  const botao = evento.target.closest("button");
  if (!botao) return;
  const nome = botao.parentElement.id.replace("simples-", "");
  if (escolhas[nome] === botao.value) return;
  escolher(nome, botao.value);
  lembrar(nome, botao.value);
  // Um resultado na tela é refeito na nova unidade: sen(30) muda de graus para radianos.
  if (nome === "angulo" && estado.antes) {
    usar("apagar");
    usar("=");
  }
});

$("abrir-simples").addEventListener("click", () => {
  janela.showModal();
  // Com o foco na janela, e não em "Fechar", o Enter calcula. Esc fecha.
  janela.focus();
});
$("fechar-simples").addEventListener("click", () => janela.close());
// Clicar fora também fecha: o fundo escurecido pertence à própria janela.
janela.addEventListener("click", (evento) => {
  const { left, right, top, bottom } = janela.getBoundingClientRect();
  const fora = evento.clientX < left || evento.clientX > right || evento.clientY < top || evento.clientY > bottom;
  if (evento.target === janela && fora) janela.close();
});
// Voltar no navegador troca de tela e não pode deixar a janela aberta.
addEventListener("hashchange", () => janela.close());

teclas.addEventListener("click", (evento) => {
  const botao = evento.target.closest("button");
  if (botao) usar(botao.dataset.tecla ?? botao.textContent);
});

// Sem isto, o botão clicado ficaria com o foco e o Enter do teclado o repetiria em vez de calcular.
for (const parte of [teclas, modos]) parte.addEventListener("mousedown", (evento) => evento.preventDefault());

// No teclado brasileiro, ^ é um acento: a tecla chega como "Dead", e a seguinte pode vir como ², ³ ou ^.
let acento = false;
function traduzir(evento) {
  const { key, code, shiftKey } = evento;
  const depoisDoAcento = acento;
  acento = key === "Dead" && shiftKey && ["Quote", "Digit6", "Backslash"].includes(code);
  if (acento) return "^";
  if (depoisDoAcento) {
    if (key === "^") return null;
    const algarismo = "⁰¹²³⁴⁵⁶⁷⁸⁹".indexOf(key);
    if (algarismo >= 0) return String(algarismo);
  }
  return DAS_FUNCOES[key.length === 1 ? key.toLowerCase() : key];
}

document.addEventListener("keydown", (evento) => {
  if (!janela.open || evento.ctrlKey || evento.altKey || evento.metaKey) return;
  if (evento.key === "Enter" && evento.target.closest?.("a, button")) return;
  if (evento.key === "Shift") return;
  const funcao = escolhas.modo === "cientifica" ? traduzir(evento) : undefined;
  const tecla = funcao ?? DO_TECLADO[evento.key] ?? evento.key;
  if (!funcao && !/^([\d,+−×÷()%=]|apagar|limpar)$/.test(tecla)) return;
  // Também evita a busca rápida que o Firefox abre com "/".
  evento.preventDefault();
  usar(tecla);
});
