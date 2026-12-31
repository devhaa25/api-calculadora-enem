// Modo claro ou escuro. Roda antes de a página aparecer, para ela não piscar na cor errada.
const CHAVE = "tema";

function lerTema() {
  try {
    return localStorage.getItem(CHAVE);
  } catch {
    return null; // Navegação que bloqueia o armazenamento: vale o modo claro.
  }
}

function aplicarTema(tema) {
  document.documentElement.dataset.tema = tema;
  const botao = document.getElementById("trocar-tema");
  // O botão mostra o modo para o qual ele leva.
  if (botao) botao.querySelector("span").textContent = tema === "escuro" ? "Modo Claro" : "Modo Escuro";
}

aplicarTema(lerTema() === "escuro" ? "escuro" : "claro");

document.addEventListener("DOMContentLoaded", () => {
  aplicarTema(document.documentElement.dataset.tema);
  document.getElementById("trocar-tema").addEventListener("click", () => {
    const tema = document.documentElement.dataset.tema === "escuro" ? "claro" : "escuro";
    aplicarTema(tema);
    try {
      localStorage.setItem(CHAVE, tema);
    } catch {
      // Sem armazenamento, a escolha vale só até a página ser fechada.
    }
  });
});
