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
  // Os botões mostram o modo para o qual levam.
  for (const botao of document.querySelectorAll(".trocar-tema")) {
    const outro = tema === "escuro" ? "Claro" : "Escuro";
    botao.setAttribute("aria-label", `Modo ${outro}`);
    // "Modo" some na barra do topo do celular, onde não há espaço (estilo.css).
    const modo = document.createElement("span");
    modo.className = "modo";
    modo.textContent = "Modo ";
    botao.querySelector("span").replaceChildren(modo, outro);
  }
}

aplicarTema(lerTema() === "escuro" ? "escuro" : "claro");

// O papel é branco: no modo escuro, a impressão usa as cores do claro e a tela volta ao normal depois.
let antesDeImprimir;
addEventListener("beforeprint", () => {
  antesDeImprimir = document.documentElement.dataset.tema;
  document.documentElement.dataset.tema = "claro";
});
addEventListener("afterprint", () => { document.documentElement.dataset.tema = antesDeImprimir; });

document.addEventListener("DOMContentLoaded", () => {
  aplicarTema(document.documentElement.dataset.tema);
  function trocar() {
    const tema = document.documentElement.dataset.tema === "escuro" ? "claro" : "escuro";
    aplicarTema(tema);
    try {
      localStorage.setItem(CHAVE, tema);
    } catch {
      // Sem armazenamento, a escolha vale só até a página ser fechada.
    }
  }
  for (const botao of document.querySelectorAll(".trocar-tema")) botao.addEventListener("click", trocar);
});
