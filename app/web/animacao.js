// Vídeos curtos, feitos com o Manim, que explicam uma ideia, e não a conta do aluno.
// Só são baixados quando o aluno pede.
function criar(tag, propriedades = {}, ...filhos) {
  const el = Object.assign(document.createElement(tag), propriedades);
  el.append(...filhos);
  return el;
}

// def: { arquivo, titulo, descricao, tamanho }. Há uma versão do vídeo para cada modo de cor.
export function montarAnimacao(def) {
  const moldura = criar("div", { className: "animacao" });
  const botao = criar("button", { type: "button" }, criar("span", { ariaHidden: "true" }, "▶\uFE0E "), `Vídeo: ${def.titulo}`, criar("small", {}, `${def.tamanho}, sem som`));
  botao.addEventListener("click", () => {
    const tema = document.documentElement.dataset.tema === "escuro" ? "escuro" : "claro";
    const caminho = `videos/${def.arquivo}-${tema}`;
    const video = criar("video", { controls: true, muted: true, playsInline: true, src: `${caminho}.mp4`, poster: `${caminho}.webp`, width: 854, height: 480 });
    video.setAttribute("aria-label", def.titulo);
    const legenda = criar("figcaption", {}, def.descricao);
    video.addEventListener("error", () => { legenda.textContent = `Não foi possível carregar o vídeo. ${def.descricao}`; });
    moldura.replaceChildren(criar("figure", { className: "grafico" }, video, legenda));
    video.focus();
    // Quem pediu menos movimento no sistema decide quando começar.
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) video.play().catch(() => {});
  });
  moldura.append(botao);
  return moldura;
}
