import { INICIO, mostrar, pressionar } from "./expressao.js";

const $ = (id) => document.getElementById(id);
const janela = $("simples");
const teclas = $("simples-teclas");
let estado = INICIO;

const DO_TECLADO = {
  ".": ",", "-": "−", "*": "×", "/": "÷",
  Enter: "=", Backspace: "apagar", Delete: "limpar",
};

function usar(tecla) {
  estado = pressionar(estado, tecla);
  const { conta, resultado, erro } = mostrar(estado);
  $("simples-conta").textContent = conta;
  $("simples-resultado").textContent = erro || resultado;
  $("simples-resultado").classList.toggle("erro", Boolean(erro));
}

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
teclas.addEventListener("mousedown", (evento) => evento.preventDefault());

document.addEventListener("keydown", (evento) => {
  if (!janela.open || evento.ctrlKey || evento.altKey || evento.metaKey) return;
  if (evento.key === "Enter" && evento.target.closest?.("a, button")) return;
  const tecla = DO_TECLADO[evento.key] ?? evento.key;
  if (!/^([\d,+−×÷()%=]|apagar|limpar)$/.test(tecla)) return;
  // Também evita a busca rápida que o Firefox abre com "/".
  evento.preventDefault();
  usar(tecla);
});
