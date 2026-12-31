// Sumário, como o de um livro: matéria, tema e cálculo, numerados. Abaixo de cada cálculo ficam as opções dele.

// Escolhas que não são um assunto: ninguém procura por elas no sumário.
const SEM_OPCOES = new Set(["sinal", "unidades", "base", "mae", "genotipo1", "cation", "heranca", "fita"]);

function criar(tag, propriedades = {}, ...filhos) {
  const el = Object.assign(document.createElement(tag), propriedades);
  el.append(...filhos);
  return el;
}

// Outros nomes pelos quais se procura um cálculo, além do título, das opções e dos conceitos do subtítulo.
const APELIDOS = {
  "segundo-grau": "bhaskara parábola delta raízes", "primeiro-grau": "função reta", "lei-dos-cossenos": "trigonometria", "lei-dos-senos": "trigonometria",
  "triangulo-retangulo": "trigonometria catetos ângulo", "ciclo-trigonometrico": "trigonometria seno cosseno tangente radianos", "estatistica": "média mediana moda desvio padrão variância",
  "variacoes-percentuais": "porcentagem acréscimo", "juros": "montante capital taxa financeira", "raizes-de-polinomio": "briot-ruffini", "divisao-de-polinomios": "briot-ruffini chave resto",
  "geometria-analitica": "distância entre pontos reta ponto médio", "sistema-linear": "cramer escalonamento equações", "numeros-complexos": "imaginário", "combinatoria": "fatorial anagrama",
  "velocidade-media": "mru", "muv": "mruv torricelli aceleração", "lancamento": "projétil oblíquo queda livre", "alavanca": "torque momento", "prensa-hidraulica": "pascal", "empuxo": "arquimedes",
  "lei-de-ohm": "tensão resistência corrente watt", "energia-eletrica": "kwh conta de luz", "refracao": "snell", "espelhos-e-lentes": "gauss imagem óptica", "energia-do-foton": "efeito fotoelétrico",
  "gases": "boyle charles", "maquina-termica": "carnot rendimento", "leis-de-kepler": "órbita planeta", "ph": "ácido base", "clapeyron": "gás ideal", "meia-vida": "radioatividade decaimento",
  "eletrolise": "faraday", "coligativas": "raoult ebulição congelamento", "concentracao": "molaridade", "estequiometria": "reagente limitante rendimento", "cruzamento": "punnett segunda lei primeira lei",
  "tipos-sanguineos": "sangue transfusão", "hardy-weinberg": "população alelos", "ligada-ao-sexo": "daltonismo hemofilia", "sintese-proteica": "rna códon aminoácido", "chargaff": "dna bases",
};

// "Função" e "funcao" são a mesma busca.
export const simplificar = (texto) => texto.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

// Campo de escolha principal do cálculo, como a figura em Geometria plana.
export function escolhaPrincipal(calculo) {
  const campo = calculo.campos.find((c) => c.tipo === "escolha");
  return campo && !SEM_OPCOES.has(campo.nome) ? campo : undefined;
}

// [{ numero, nome, id, temas: [{ numero, nome, calculos: [{ numero, titulo, destino, opcoes: [{ nome, destino }] }] }] }]
export function organizar(materias) {
  return materias.map((materia, i) => {
    const temas = new Map();
    for (const calculo of materia.calculos) temas.set(calculo.grupo, [...(temas.get(calculo.grupo) ?? []), calculo]);
    return {
      numero: `${i + 1}`, nome: materia.nome, id: materia.id,
      temas: [...temas].map(([nome, calculos], j) => ({
        numero: `${i + 1}.${j + 1}`, nome,
        calculos: calculos.map((calculo, k) => {
          const campo = escolhaPrincipal(calculo);
          const destino = `#${materia.id}/${calculo.rota}`;
          return {
            numero: `${i + 1}.${j + 1}.${k + 1}`, titulo: calculo.titulo, destino, video: Boolean(calculo.animacao),
            conceitos: [...(calculo.introducao ?? []).map(([termo]) => termo), ...Object.values(calculo.por_opcao?.opcoes ?? {}).flatMap((o) => (o.introducao ?? []).map(([termo]) => termo)), APELIDOS[calculo.rota] ?? "", calculo.animacao ? "vídeo animação" : ""].join(" "),
            opcoes: campo ? [...campo.opcoes, ...(campo.botoes ?? [])].map(([valor, texto]) => ({ nome: texto, destino: `${destino}/${valor}` })) : [],
          };
        }),
      })),
    };
  });
}

// Fica com o que tem todas as palavras da busca no nome do tema, no título, em uma opção ou nos conceitos.
export function filtrar(sumario, busca) {
  const palavras = simplificar(busca).split(/\s+/).filter(Boolean);
  if (!palavras.length) return sumario;
  const tem = (texto) => palavras.every((p) => simplificar(texto).includes(p));
  return sumario.map((materia) => ({
    ...materia,
    temas: materia.temas.map((tema) => ({
      ...tema,
      calculos: tem(`${materia.nome} ${tema.nome}`) ? tema.calculos : tema.calculos.flatMap((c) => {
        if (tem(c.titulo)) return [c];
        const opcoes = c.opcoes.filter((o) => tem(`${c.titulo} ${o.nome}`));
        if (opcoes.length) return [{ ...c, opcoes }];
        return tem(`${c.titulo} ${c.conceitos}`) ? [c] : [];
      }),
    })).filter((tema) => tema.calculos.length),
  })).filter((materia) => materia.temas.length);
}

export const contar = (sumario) => sumario.flatMap((m) => m.temas.flatMap((t) => t.calculos)).length;

function desenharCalculo({ titulo, destino, numero, opcoes, video }) {
  const item = criar("li", {}, criar("a", { href: destino, className: "entrada" },
    criar("span", {}, video ? `${titulo} (vídeo)` : titulo), criar("span", { className: "pontilhado" }), criar("span", { className: "numero" }, numero)));
  if (opcoes.length) {
    const links = opcoes.flatMap((o, i) => [i ? " · " : "", criar("a", { href: o.destino }, o.nome)]);
    item.append(criar("p", { className: "opcoes" }, ...links));
  }
  return item;
}

function desenharTema({ nome, numero, calculos }) {
  return criar("div", { className: "tema" }, criar("h3", {}, criar("span", { className: "numero" }, numero), ` ${nome}`),
    criar("ul", {}, ...calculos.map(desenharCalculo)));
}

function desenharMateria({ nome, numero, id, temas }) {
  return criar("section", { className: `capitulo ${id}`, id: `capitulo-${id}` },
    criar("h2", {}, criar("span", { className: "numero" }, numero), ` ${nome}`), ...temas.map(desenharTema));
}

// el: { busca, atalhos, contagem, lista }, os elementos da página.
export function montarSumario(materias, el) {
  const sumario = organizar(materias);
  function atualizar() {
    const achados = filtrar(sumario, el.busca.value);
    const total = contar(achados);
    el.contagem.textContent = total === 0 ? "Nenhum cálculo encontrado. Tente outra palavra."
      : total === 1 ? "1 cálculo" : `${total} cálculos`;
    // Poucos resultados ficam em uma coluna só, para o tema não se separar dos cálculos.
    el.lista.classList.toggle("curta", total < 15);
    el.lista.replaceChildren(...achados.map(desenharMateria));
  }
  el.atalhos.replaceChildren(...sumario.map((materia) => {
    const botao = criar("button", { type: "button", className: materia.id }, `${materia.numero} ${materia.nome}`);
    botao.addEventListener("click", () => {
      el.busca.value = "";
      atualizar();
      document.getElementById(`capitulo-${materia.id}`).scrollIntoView({ block: "start" });
    });
    return botao;
  }));
  el.busca.addEventListener("input", atualizar);
  // Enter abre o primeiro resultado da busca.
  el.busca.addEventListener("keydown", (e) => {
    if (e.key !== "Enter" || !el.busca.value.trim()) return;
    const primeiro = el.lista.querySelector(".entrada");
    if (primeiro) location.hash = primeiro.getAttribute("href");
  });
  atualizar();
}
