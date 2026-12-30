// Campos em que os números são digitados dentro da matriz ou das equações.
import { escreverNumero, lerNumero } from "./numeros.js";

let contador = 0;

function criar(tag, classe, ...filhos) {
  const el = document.createElement(tag);
  if (classe) el.className = classe;
  el.append(...filhos);
  return el;
}

function criarSeletor(rotulo, maximo, minimo = 1) {
  const select = criar("select");
  for (let n = minimo; n <= maximo; n++) select.append(new Option(n, n));
  select.value = 2;
  return { select, el: criar("label", "tamanho", rotulo, " ", select) };
}

// Células guardadas por posição, para que mudar o tamanho não apague o que foi digitado.
function criarCelulas(nomear) {
  const guardadas = new Map();
  const aviso = criar("p", "aviso");
  aviso.id = `aviso-grade-${++contador}`;
  aviso.hidden = true;

  function celula(i, j) {
    const chave = `${i},${j}`;
    if (!guardadas.has(chave)) {
      const input = criar("input", "celula");
      Object.assign(input, { type: "text", autocapitalize: "none", spellcheck: false, ariaLabel: nomear(i, j) });
      input.setAttribute("aria-label", nomear(i, j));
      input.setAttribute("aria-describedby", aviso.id);
      input.addEventListener("input", () => {
        input.removeAttribute("aria-invalid");
        aviso.hidden = true;
      });
      guardadas.set(chave, input);
    }
    return guardadas.get(chave);
  }

  function ler(posicoes) {
    let primeira;
    let mensagem;
    const valores = posicoes.map((linha) => linha.map(([i, j]) => {
      const input = celula(i, j);
      const texto = input.value.trim();
      try {
        if (!texto) throw new Error("Preencha todos os espaços. Se não houver valor, use 0.");
        input.removeAttribute("aria-invalid");
        return lerNumero(texto);
      } catch (erro) {
        input.setAttribute("aria-invalid", "true");
        primeira ??= input;
        mensagem ??= erro.message;
        return undefined;
      }
    }));
    aviso.textContent = mensagem ?? "";
    aviso.hidden = !mensagem;
    if (primeira) throw Object.assign(new Error(mensagem), { entrada: primeira });
    return valores;
  }

  function limpar() {
    guardadas.clear();
    aviso.hidden = true;
  }
  return { celula, ler, limpar, aviso };
}

const faixa = (n) => Array.from({ length: n }, (_, i) => i);

// def.quadrada: matriz com linhas = colunas; def.maximo: maior tamanho aceito.
export function criarMatriz(def) {
  const celulas = criarCelulas((i, j) => `${def.rotulo}, linha ${i + 1}, coluna ${j + 1}`);
  const linhas = criarSeletor(def.quadrada ? "Ordem" : "Linhas", def.maximo);
  const colunas = criarSeletor("Colunas", def.maximo);
  const grade = criar("div", "matriz");
  const tamanho = () => [+linhas.select.value, +(def.quadrada ? linhas : colunas).select.value];

  function desenhar() {
    const [m, n] = tamanho();
    grade.style.gridTemplateColumns = `repeat(${n}, minmax(2.75rem, 4.5rem))`;
    grade.replaceChildren(...faixa(m).flatMap((i) => faixa(n).map((j) => celulas.celula(i, j))));
  }
  linhas.select.addEventListener("change", desenhar);
  colunas.select.addEventListener("change", desenhar);
  const posicoes = () => faixa(tamanho()[0]).map((i) => faixa(tamanho()[1]).map((j) => [i, j]));

  return {
    nome: def.nome,
    // Só interessa à fórmula do topo saber se a matriz está completa.
    texto: () => (posicoes().flat().every(([i, j]) => celulas.celula(i, j).value.trim()) ? "completa" : ""),
    el: criar("fieldset", "grade largo", criar("legend", "", def.rotulo),
      criar("div", "tamanhos", linhas.el, ...(def.quadrada ? [] : [colunas.el])), grade, celulas.aviso),
    ler: () => celulas.ler(posicoes()),
    escrever(valores) {
      celulas.limpar();
      linhas.select.value = valores?.length ?? 2;
      colunas.select.value = valores?.[0].length ?? 2;
      desenhar();
      valores?.forEach((linha, i) => linha.forEach((v, j) => { celulas.celula(i, j).value = escreverNumero(v); }));
    },
  };
}

// Preenche dois dados da API: os coeficientes e os termos independentes.
export function criarSistema(def) {
  const [coeficientes, termos] = def.nomes;
  const letras = "xyz";
  const TERMO = "termo";
  const celulas = criarCelulas((i, j) =>
    `Equação ${i + 1}, ${j === TERMO ? "termo depois do igual" : `número que multiplica ${letras[j]}`}`);
  const ordem = criarSeletor("Número de equações", 3, 2);
  const sistema = criar("div", "sistema");

  function desenhar() {
    const n = +ordem.select.value;
    sistema.replaceChildren(...faixa(n).map((i) => criar("div", "equacao",
      ...faixa(n).flatMap((j) => [j ? "+" : "", criar("span", "parcela", celulas.celula(i, j), letras[j])]),
      criar("span", "parcela", "=", celulas.celula(i, TERMO)))));
  }
  ordem.select.addEventListener("change", desenhar);

  return {
    el: criar("fieldset", "grade largo", criar("legend", "", def.rotulo), criar("div", "tamanhos", ordem.el), sistema, celulas.aviso),
    ler() {
      const n = +ordem.select.value;
      const lidos = celulas.ler(faixa(n).map((i) => [...faixa(n).map((j) => [i, j]), [i, TERMO]]));
      return { [coeficientes]: lidos.map((l) => l.slice(0, n)), [termos]: lidos.map((l) => l[n]) };
    },
    escrever(valores) {
      celulas.limpar();
      const matriz = valores[coeficientes];
      ordem.select.value = matriz?.length ?? 2;
      desenhar();
      matriz?.forEach((linha, i) => {
        linha.forEach((v, j) => { celulas.celula(i, j).value = escreverNumero(v); });
        celulas.celula(i, TERMO).value = escreverNumero(valores[termos][i]);
      });
    },
  };
}
