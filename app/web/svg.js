// Ajudantes dos desenhos em SVG, usados pelos gráficos de todas as matérias.
export function svg(tag, atributos = {}, ...filhos) {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [nome, valor] of Object.entries(atributos)) if (valor !== undefined) el.setAttribute(nome, valor);
  el.append(...filhos);
  return el;
}

export function criar(tag, classe, ...filhos) {
  const el = document.createElement(tag);
  if (classe) el.className = classe;
  el.append(...filhos);
  return el;
}

// Em telas estreitas, o quadro tem menos unidades: assim as letras não encolhem junto com o desenho.
export const telaEstreita = () => matchMedia("(max-width: 46rem)").matches;

export const quadro = (largura, altura, descricao, ...filhos) =>
  svg("svg", { viewBox: `0 0 ${largura} ${altura}`, role: "img", "aria-label": descricao }, ...filhos);

// Barras deitadas, para comparar partes ou chances. itens: [{ nome, valor, texto, cor }]; valor em qualquer unidade, sem negativos. cor: de 1 a 5, como em estilo.css.
export function barras(itens, descricao, legenda) {
  const L = telaEstreita() ? 360 : 600;
  const [alto, margem] = [34, 14];
  const letras = Math.max(...itens.map((i) => i.nome.length));
  const inicio = Math.min(margem + letras * 9 + 10, L * 0.45);
  const fim = L - margem - Math.max(...itens.map((i) => i.texto.length)) * 9 - 8;
  const maior = Math.max(...itens.map((i) => i.valor)) || 1;
  const A = 2 * margem + itens.length * alto;
  const partes = itens.flatMap(({ nome, valor, texto, cor = 1 }, i) => {
    const y = margem + i * alto;
    const largura = ((fim - inicio) * valor) / maior;
    return [svg("text", { x: inicio - 8, y: y + 22, style: "text-anchor: end" }, nome),
      svg("rect", { x: inicio, y: y + 5, width: Math.max(largura, 1), height: alto - 10, class: `barra cor-${cor}` }),
      svg("text", { x: inicio + largura + 8, y: y + 22, style: "text-anchor: start" }, texto)];
  });
  return criar("figure", "grafico", quadro(L, A, `${descricao}. ${itens.map((i) => `${i.nome}: ${i.texto}`).join("; ")}.`, ...partes),
    ...(legenda ? [criar("figcaption", "", legenda)] : []));
}
