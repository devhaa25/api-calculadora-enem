// Conversões numéricas e de unidades, sem depender da tela.
// As contas usam frações de inteiros exatos, como na calculadora simples.
import { dez, escrever, fracao } from "./expressao.js";

const MAIOR_EXPOENTE = 30;
const DECIMAL = /^([+-]?)(\d*)(?:,(\d*))?$/;
const INVALIDO = "Número inválido. Exemplos: 3, -2,5, 1/2, 25% ou 2*10^-5.";

function decimal(texto) {
  const partes = texto.match(DECIMAL);
  if (!partes || !(partes[2] || partes[3])) throw new Error(INVALIDO);
  const [, sinal, inteira, casas = ""] = partes;
  const valor = fracao(BigInt(inteira + casas), dez(casas.length));
  return sinal === "-" ? { n: -valor.n, d: valor.d } : valor;
}

const vezes = (a, b) => fracao(a.n * b.n, a.d * b.d);
const dividir = (a, b) => fracao(a.n * b.d, a.d * b.n);
const mais = (a, b) => fracao(a.n * b.d + b.n * a.d, a.d * b.d);
const potencia = (e) => (e < 0 ? { n: 1n, d: dez(-e) } : { n: dez(e), d: 1n });

export function ler(original) {
  let texto = original.replace(/\s/g, "").replace(/[−–]/g, "-");
  if (!texto) throw new Error("Digite um valor.");
  if (texto.length > 40) throw new Error("Use no máximo 40 caracteres.");
  if (/^[+-]?[1-9]\d{0,2}(\.\d{3})+$/.test(texto)) {
    throw new Error(`Escreva ${texto.replaceAll(".", "")} para milhar ou use vírgula para decimal.`);
  }
  if (/^[+-]?\d{1,3}(\.\d{3})+,\d+%?$/.test(texto)) texto = texto.replaceAll(".", "");
  texto = texto.replaceAll(".", ",");
  if (texto.endsWith("%")) return vezes(ler(texto.slice(0, -1)), { n: 1n, d: 100n });

  const cientifica = texto.match(/^(?:(.+)[*·x×])?10\^\(?([+-]?\d+)\)?$/i);
  if (cientifica) {
    const expoente = Number(cientifica[2]);
    if (Math.abs(expoente) > MAIOR_EXPOENTE) throw new Error(`Use expoentes de -${MAIOR_EXPOENTE} a ${MAIOR_EXPOENTE}.`);
    return vezes(decimal(cientifica[1] ?? "1"), potencia(expoente));
  }
  const partes = texto.split("/");
  if (partes.length > 2) throw new Error(INVALIDO);
  if (partes.length === 1) return decimal(texto);
  const [cima, baixo] = partes.map(decimal);
  if (baixo.n === 0n) throw new Error("O denominador não pode ser zero.");
  return dividir(cima, baixo);
}

/* ---------- unidades ---------- */

const f = (texto) => ler(texto);
// Cada unidade: símbolo, nome e quanto vale na unidade de fator 1.
const TABELAS = {
  comprimento: ["Comprimento", "km", "m", [
    ["km", "quilômetro", "1000"], ["hm", "hectômetro", "100"], ["dam", "decâmetro", "10"], ["m", "metro", "1"],
    ["dm", "decímetro", "1/10"], ["cm", "centímetro", "1/100"], ["mm", "milímetro", "1/1000"],
    ["μm", "micrômetro", "10^-6"], ["nm", "nanômetro", "10^-9"], ["pol", "polegada", "0,0254"],
  ]],
  area: ["Área", "ha", "m²", [
    ["km²", "quilômetro quadrado", "10^6"], ["ha", "hectare", "10000"], ["m²", "metro quadrado", "1"],
    ["dm²", "decímetro quadrado", "1/100"], ["cm²", "centímetro quadrado", "10^-4"], ["mm²", "milímetro quadrado", "10^-6"],
  ]],
  volume: ["Volume e capacidade", "m³", "L", [
    ["m³", "metro cúbico", "1000"], ["dm³", "decímetro cúbico", "1"], ["cm³", "centímetro cúbico", "1/1000"],
    ["mm³", "milímetro cúbico", "10^-6"], ["L", "litro", "1"], ["mL", "mililitro", "1/1000"],
  ]],
  massa: ["Massa", "kg", "g", [
    ["t", "tonelada", "10^6"], ["@", "arroba", "15000"], ["kg", "quilograma", "1000"], ["g", "grama", "1"],
    ["mg", "miligrama", "1/1000"], ["μg", "micrograma", "10^-6"],
  ]],
  tempo: ["Tempo", "h", "s", [
    ["semana", "semana", "604800"], ["dia", "dia", "86400"], ["h", "hora", "3600"], ["min", "minuto", "60"],
    ["s", "segundo", "1"], ["ms", "milissegundo", "1/1000"],
  ]],
  velocidade: ["Velocidade", "km/h", "m/s", [
    ["km/h", "quilômetro por hora", "1/3,6"], ["m/s", "metro por segundo", "1"], ["m/min", "metro por minuto", "1/60"],
    ["cm/s", "centímetro por segundo", "1/100"], ["km/s", "quilômetro por segundo", "1000"],
  ]],
  densidade: ["Densidade", "g/cm³", "kg/m³", [
    ["g/cm³", "grama por centímetro cúbico", "1000"], ["kg/L", "quilograma por litro", "1000"],
    ["kg/m³", "quilograma por metro cúbico", "1"], ["g/L", "grama por litro", "1"],
  ]],
  pressao: ["Pressão", "atm", "Pa", [
    ["atm", "atmosfera", "101325"], ["bar", "bar", "100000"], ["kPa", "quilopascal", "1000"],
    ["mmHg", "milímetro de mercúrio", "101325/760"],
    // Libra-força por polegada quadrada: 0,45359237·9,80665 / 0,0254².
    ["psi", "libra por polegada quadrada", "44482216152605/6451600000"], ["Pa", "pascal", "1"],
  ], ["atm", "Muitos exercícios arredondam 1 atm para 10^5 Pa."]],
  energia: ["Energia", "kWh", "J", [
    ["kWh", "quilowatt-hora", "3600000"], ["kcal", "quilocaloria", "4180"], ["cal", "caloria", "4,18"],
    ["kJ", "quilojoule", "1000"], ["J", "joule", "1"], ["eV", "elétron-volt", "1,6*10^-19"],
  ], ["cal", "Aqui, 1 cal = 4,18 J. Alguns exercícios usam 4 ou 4,2: confira o enunciado."]],
  potencia: ["Potência", "cv", "W", [
    ["MW", "megawatt", "10^6"], ["kW", "quilowatt", "1000"], ["W", "watt", "1"], ["cv", "cavalo-vapor", "735,5"],
  ]],
};
const PI = f("3,14159265358979323846");

export const TIPOS = {
  numero: { nome: "Número: fração, decimal e porcentagem" },
  ...Object.fromEntries(Object.entries(TABELAS).map(([id, [nome, de, para, unidades, nota]]) => [id, {
    nome, de, para, nota, unidades: unidades.map(([simbolo, extenso, fator]) => ({ simbolo, nome: extenso, fator: f(fator) })),
  }])),
  temperatura: {
    nome: "Temperatura", de: "°C", para: "K",
    unidades: [["°C", "grau Celsius"], ["°F", "grau Fahrenheit"], ["K", "kelvin"]].map(([simbolo, nome]) => ({ simbolo, nome })),
  },
  angulo: {
    nome: "Ângulo", de: "°", para: "rad",
    unidades: [["°", "grau"], ["rad", "radiano"], ["voltas", "volta completa"]].map(([simbolo, nome]) => ({ simbolo, nome })),
  },
};

// Decimal exato só tem 2 e 5 no denominador; os outros são dízimas.
function finito({ d }) {
  for (const primo of [2n, 5n]) while (d % primo === 0n) d /= primo;
  return d === 1n;
}

// escrever() arredonda em 12 algarismos: só vale "=" se nada foi perdido.
function igualA(valor) {
  const texto = escrever(valor);
  const lido = texto.replace("−", "-").replace(/×10(.+)$/, (_, e) =>
    `*10^${e.replace("⁻", "-").replace(/[⁰¹²³⁴-⁹]/g, (c) => "⁰¹²³⁴⁵⁶⁷⁸⁹".indexOf(c))}`);
  const [mantissa, expoente = "0"] = lido.split("*10^");
  const volta = vezes(decimal(mantissa), potencia(Number(expoente)));
  return { texto, sinal: volta.n === valor.n && volta.d === valor.d ? "=" : "≈" };
}

function cientifica(valor) {
  if (valor.n === 0n) return null;
  const modulo = { n: valor.n < 0n ? -valor.n : valor.n, d: valor.d };
  let expoente = String(modulo.n).length - String(modulo.d).length;
  const cabe = (e) => {
    const m = vezes(modulo, potencia(-e));
    return m.n >= m.d;
  };
  if (!cabe(expoente)) expoente--;
  let mantissa = igualA(vezes(valor, potencia(-expoente)));
  // 9,9999999999999 arredonda para 10.
  if (/^−?10$/.test(mantissa.texto)) {
    expoente++;
    mantissa = { ...igualA(vezes(valor, potencia(-expoente))), texto: mantissa.texto.replace("10", "1"), sinal: "≈" };
  }
  return { ...mantissa, texto: `${mantissa.texto}·10^${expoente}` };
}

function converterNumero(valor) {
  const { n, d } = valor;
  const formas = [];
  const emDecimal = igualA(valor);
  const marcar = ({ sinal, texto }) => (sinal === "≈" ? `≈ ${texto}` : texto);
  formas.push(["Fração", d === 1n ? String(n).replace("-", "−") : `${String(n).replace("-", "−")} / ${d}`]);
  formas.push(["Decimal", marcar(emDecimal)]);
  formas.push(["Porcentagem", `${marcar(igualA(vezes(valor, { n: 100n, d: 1n })))}%`]);
  const notacao = cientifica(valor);
  if (notacao) formas.push(["Notação científica", marcar(notacao)]);
  const conta = finito(valor)
    ? "Decimal para porcentagem: multiplique por 100. Decimal para fração: escreva sobre 10, 100, 1000… e simplifique."
    : "O denominador simplificado tem um fator primo diferente de 2 e 5: por isso o decimal é uma dízima periódica.";
  return { formas, contas: [conta] };
}

const um = { n: 1n, d: 1n };
const de = (n, d = 1) => ({ n: BigInt(n), d: BigInt(d) });

function converterTemperatura(valor, origem, destino) {
  const zero = f("273,15");
  const paraC = { "°C": (v) => v, "°F": (v) => vezes(mais(v, de(-32)), de(5, 9)), K: (v) => mais(v, { n: -zero.n, d: zero.d }) };
  const deC = { "°C": (v) => v, "°F": (v) => mais(vezes(v, de(9, 5)), de(32)), K: (v) => mais(v, zero) };
  const celsius = paraC[origem](valor);
  if (mais(celsius, zero).n < 0n) throw new Error("Não existe temperatura abaixo do zero absoluto: 0 K, ou −273,15 °C.");
  const contas = {
    "°C": { "°F": "°F = 1,8·°C + 32", K: "K = °C + 273,15" },
    "°F": { "°C": "°C = (°F - 32) / 1,8", K: "K = (°F - 32) / 1,8 + 273,15" },
    K: { "°C": "°C = K - 273,15", "°F": "°F = 1,8·(K - 273,15) + 32" },
  };
  const nota = origem === "K" || destino === "K" ? ["Muitos exercícios arredondam 273,15 para 273."] : [];
  return { valor: deC[destino](celsius), contas: [contas[origem][destino], ...nota].filter(Boolean) };
}

function converterAngulo(valor, origem, destino) {
  const volta = { "°": de(360), rad: vezes(PI, de(2)), voltas: um };
  const convertido = vezes(dividir(valor, volta[origem]), volta[destino]);
  if (destino === "rad") {
    // O aluno espera a resposta em função de π.
    const { n, d } = vezes(dividir(valor, volta[origem]), de(2));
    const cima = n === 1n ? "π" : n === -1n ? "−π" : `${String(n).replace("-", "−")}·π`;
    return { valor: convertido, aproximado: true, contas: ["180° = π rad", `Em radianos, em função de π: ${n === 0n ? "0" : d === 1n ? cima : `${cima} / ${d}`}`] };
  }
  return {
    valor: convertido, aproximado: origem === "rad",
    contas: [origem === "rad" ? "π rad = 180°, com π ≈ 3,14159" : "1 volta = 360°"],
  };
}

// Aceita π/3, 2π/3 e 2*π: o que multiplica π é lido como um número comum.
function converterEmPi(texto, destino) {
  const limpo = texto.replace(/\s/g, "").replace(/[*·×]?(π|pi)/i, "");
  const vezesPi = ler(/^[+\-−–]?(\/|$)/.test(limpo) ? limpo.replace(/^([+\-−–]?)/, "$11") : limpo);
  const valor = { "°": vezes(vezesPi, de(180)), rad: vezes(vezesPi, PI), voltas: vezes(vezesPi, de(1, 2)) }[destino];
  const { sinal, texto: numero } = igualA(valor);
  const unidade = destino === "°" ? "°" : ` ${destino}`;
  return {
    resultado: `${texto.trim()} rad ${destino === "rad" ? "≈" : sinal} ${numero}${unidade}`,
    contas: [destino === "rad" ? "Com π ≈ 3,14159" : "π rad = 180°: troque π por 180°."],
  };
}

// Sem fator exato entre as duas, o caminho é passar pela unidade de fator 1.
function passandoPelaBase(tipo, origem, a, destino, b) {
  const { simbolo } = tipo.unidades.find((u) => u.fator.n === 1n && u.fator.d === 1n);
  const [x, y] = [igualA(a), igualA(b)];
  return `1 ${origem} ${x.sinal} ${x.texto} ${simbolo} e 1 ${destino} ${y.sinal} ${y.texto} ${simbolo}: multiplique por ${x.texto} e divida por ${y.texto}.`;
}

function converterUnidade(valor, tipo, origem, destino) {
  const { fator: a } = tipo.unidades.find((u) => u.simbolo === origem);
  const { fator: b } = tipo.unidades.find((u) => u.simbolo === destino);
  const razao = dividir(a, b);
  const inversa = dividir(b, a);
  // Prefere a relação com número exato e maior que 1: 1 m/s = 3,6 km/h, e não 1 km/h = 0,2777… m/s.
  const direta = finito(razao) && (razao.n >= razao.d || !finito(inversa)) || !finito(inversa) && razao.n >= razao.d;
  const relacao = igualA(direta ? razao : inversa);
  const [x, y] = direta ? [origem, destino] : [destino, origem];
  const conta = razao.n === razao.d
    ? `1 ${origem} = 1 ${destino}: o número não muda.`
    : relacao.sinal === "="
      ? `1 ${x} = ${relacao.texto} ${y}: ${direta ? "multiplique" : "divida"} por ${relacao.texto}.`
      : passandoPelaBase(tipo, origem, a, destino, b);
  const [unidade, nota] = tipo.nota ?? [];
  const usaNota = [origem, destino].some((u) => u === unidade || u === `k${unidade}`);
  return { valor: vezes(valor, razao), contas: usaNota ? [conta, nota] : [conta] };
}

// Devolve { formas } para números, ou { resultado } para unidades, sempre com as contas.
export function converter(idTipo, texto, origem, destino) {
  if (idTipo === "angulo" && origem === "rad" && /π|pi/i.test(texto)) return converterEmPi(texto, destino);
  const valor = ler(texto);
  if (idTipo === "numero") return converterNumero(valor);
  const tipo = TIPOS[idTipo];
  if (valor.n < 0n && idTipo !== "temperatura" && idTipo !== "angulo") throw new Error("Esta medida não pode ser negativa.");
  const especiais = { temperatura: converterTemperatura, angulo: converterAngulo };
  const { valor: convertido, aproximado, contas } = origem === destino
    ? { valor, contas: ["As duas unidades são iguais."] }
    : especiais[idTipo] ? especiais[idTipo](valor, origem, destino) : converterUnidade(valor, tipo, origem, destino);
  const antes = igualA(valor);
  const depois = igualA(convertido);
  const unir = (numero, unidade) => (unidade === "°" ? `${numero}°` : `${numero} ${unidade}`);
  const sinal = aproximado && convertido.n !== 0n ? "≈" : antes.sinal === "≈" ? "≈" : depois.sinal;
  return { resultado: `${unir(antes.texto, origem)} ${sinal} ${unir(depois.texto, destino)}`, contas };
}
