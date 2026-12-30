import { converter, TIPOS } from "./conversoes.js";
import { montarFormula } from "./formula.js";

const $ = (id) => document.getElementById(id);
const janela = $("conversor");
const [tipo, valor, de, para, aviso, resposta] =
  ["tipo", "valor", "de", "para", "aviso", "resposta"].map((id) => $(`conversor-${id}`));

function criar(tag, classe, ...filhos) {
  const el = document.createElement(tag);
  if (classe) el.className = classe;
  el.append(...filhos);
  return el;
}

function atualizar() {
  const vazio = !valor.value.trim();
  aviso.hidden = true;
  valor.removeAttribute("aria-invalid");
  resposta.replaceChildren();
  if (vazio) return;
  try {
    const { formas, resultado, contas } = converter(tipo.value, valor.value, de.value, para.value);
    if (formas) {
      resposta.append(criar("dl", "", ...formas.flatMap(([nome, texto]) =>
        [criar("dt", "", nome), criar("dd", "", ...montarFormula(texto))])));
    } else {
      resposta.append(criar("p", "resultado", ...montarFormula(resultado)));
    }
    resposta.append(...contas.map((conta) => criar("p", "conta", ...montarFormula(conta))));
  } catch (erro) {
    aviso.textContent = erro.message;
    aviso.hidden = false;
    valor.setAttribute("aria-invalid", "true");
  }
}

function trocarTipo() {
  const { unidades, de: origem, para: destino } = TIPOS[tipo.value];
  $("conversor-unidades").hidden = !unidades;
  valor.placeholder = unidades ? "Ex.: 72 ou 2,5*10^3" : "Ex.: 3/8, 0,375 ou 37,5%";
  for (const [select, escolhida] of [[de, origem], [para, destino]]) {
    select.replaceChildren(...(unidades ?? []).map((u) => new Option(`${u.simbolo} (${u.nome})`, u.simbolo)));
    if (unidades) select.value = escolhida;
  }
  atualizar();
}

tipo.append(...Object.entries(TIPOS).map(([id, { nome }]) => new Option(nome, id)));
trocarTipo();
tipo.addEventListener("change", trocarTipo);
valor.addEventListener("input", atualizar);
de.addEventListener("change", atualizar);
para.addEventListener("change", atualizar);
$("conversor-trocar").addEventListener("click", () => {
  [de.value, para.value] = [para.value, de.value];
  atualizar();
});
// O resultado já aparece enquanto se digita: o Enter não pode recarregar a página.
$("conversor-campos").addEventListener("submit", (evento) => evento.preventDefault());

$("abrir-conversor").addEventListener("click", () => {
  janela.showModal();
  valor.focus();
});
$("fechar-conversor").addEventListener("click", () => janela.close());
// Clicar no fundo escurecido, que pertence à própria janela, também fecha.
janela.addEventListener("click", (evento) => {
  const { left, right, top, bottom } = janela.getBoundingClientRect();
  const fora = evento.clientX < left || evento.clientX > right || evento.clientY < top || evento.clientY > bottom;
  if (evento.target === janela && fora) janela.close();
});
addEventListener("hashchange", () => janela.close());
