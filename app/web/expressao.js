// Calculadora simples: lê e resolve a expressão, sem depender da tela.
// As contas usam frações de inteiros exatos, por isso 0,1 + 0,2 dá 0,3 e 1 ÷ 3 × 3 dá 1.

const ALGARISMOS = 12;
const MAXIMO_DE_CARACTERES = 100;
const MAIOR_EXPOENTE = 99;
const OPERADORES = "+−×÷";

export const dez = (expoente) => 10n ** BigInt(expoente);

export function fracao(n, d) {
  let [a, b] = [n < 0n ? -n : n, d < 0n ? -d : d];
  while (b) [a, b] = [b, a % b];
  if (d < 0n) a = -a;
  return { n: n / a, d: d / a };
}

const CONTAS = {
  "+": (a, b) => fracao(a.n * b.d + b.n * a.d, a.d * b.d),
  "−": (a, b) => fracao(a.n * b.d - b.n * a.d, a.d * b.d),
  "×": (a, b) => fracao(a.n * b.n, a.d * b.d),
  "÷": (a, b) => {
    if (b.n === 0n) throw new Error("Não é possível dividir por zero.");
    return fracao(a.n * b.d, a.d * b.n);
  },
};

function lerDecimal(texto) {
  const [inteira, decimal = ""] = texto.split(",");
  return fracao(BigInt(inteira + decimal), dez(decimal.length));
}

// inicial é o resultado exato da conta anterior, quando a expressão continua a partir dele.
export function avaliar(texto, inicial) {
  const partes = texto.match(/\d+(,\d*)?|,\d+|\S/g) ?? [];
  if (inicial) partes.unshift(inicial);
  let i = 0;

  function soma() {
    let total = produto();
    while (partes[i] === "+" || partes[i] === "−") total = CONTAS[partes[i++]](total, produto());
    return total;
  }

  function produto() {
    let total = comSinal();
    while (partes[i] === "×" || partes[i] === "÷") total = CONTAS[partes[i++]](total, comSinal());
    return total;
  }

  function comSinal() {
    if (partes[i] === "−") {
      i++;
      const { n, d } = comSinal();
      return { n: -n, d };
    }
    let valor = termo();
    for (; partes[i] === "%"; i++) valor = fracao(valor.n, valor.d * 100n);
    return valor;
  }

  function termo() {
    const parte = partes[i++];
    if (parte === undefined) throw new Error("A conta está incompleta: falta um número no final.");
    if (typeof parte === "object") return parte;
    if (/\d/.test(parte)) return lerDecimal(parte);
    if (parte === "(") {
      const valor = soma();
      if (partes[i] === undefined) throw new Error("Falta fechar um parêntese.");
      if (partes[i++] !== ")") throw new Error("Falta um sinal entre dois números.");
      return valor;
    }
    if (parte === ")" || parte === "%" || OPERADORES.includes(parte)) {
      throw new Error(`A conta está incompleta: falta um número antes de “${parte}”.`);
    }
    throw new Error(`“${parte}” não faz parte de uma conta.`);
  }

  const valor = soma();
  if (partes[i] === ")") throw new Error("Há um parêntese fechado sem ter sido aberto.");
  if (i < partes.length) throw new Error("Falta um sinal entre dois números.");
  return valor;
}

export function escrever({ n, d }) {
  if (n === 0n) return "0";
  const sinal = n < 0n ? "−" : "";
  const modulo = n < 0n ? -n : n;
  // Divide modulo/d por 10^e.
  const reduzir = (e) => (e < 0 ? [modulo * dez(-e), d] : [modulo, d * dez(e)]);

  let expoente = String(modulo).length - String(d).length;
  const [cima, baixo] = reduzir(expoente);
  if (cima < baixo) expoente--;
  const [a, b] = reduzir(expoente - ALGARISMOS + 1);
  let digitos = String((2n * a + b) / (2n * b));
  if (digitos.length > ALGARISMOS) expoente++; // 9,99… arredondado para 10
  digitos = digitos.replace(/0+$/, "");

  if (Math.abs(expoente) > MAIOR_EXPOENTE) {
    throw new Error(`O resultado é ${expoente > 0 ? "grande" : "pequeno"} demais para esta calculadora.`);
  }
  const comVirgula = (inteira, decimal) => sinal + inteira + (decimal && `,${decimal}`);
  if (expoente >= ALGARISMOS || expoente < -6) {
    const elevado = String(expoente).replace(/./g, (c) => (c === "-" ? "⁻" : "⁰¹²³⁴⁵⁶⁷⁸⁹"[c]));
    return `${comVirgula(digitos[0], digitos.slice(1))}×10${elevado}`;
  }
  if (expoente < 0) return comVirgula("0", "0".repeat(-expoente - 1) + digitos);
  digitos = digitos.padEnd(expoente + 1, "0");
  return comVirgula(digitos.slice(0, expoente + 1), digitos.slice(expoente + 1));
}

/* ---------- digitação ---------- */

// base: resultado { valor, texto } de onde a conta continua; texto: o que foi digitado depois dela.
// antes: a conta que acabou de ser resolvida, enquanto nada mais foi digitado.
export const INICIO = { base: null, texto: "", antes: null, erro: "" };

function acrescentar(texto, tecla, temBase) {
  const ultimo = texto.at(-1) ?? (temBase ? ")" : "");

  if (OPERADORES.includes(tecla)) {
    if (tecla === "−" && (!ultimo || "(×÷".includes(ultimo))) return texto + tecla;
    // Um operador logo após outro corrige o anterior.
    const semOperador = texto.replace(/[+−×÷]+$/, "");
    const podeOperar = semOperador ? !semOperador.endsWith("(") : temBase;
    return podeOperar ? semOperador + tecla : texto;
  }
  if (tecla === ")" || tecla === "%") return texto + tecla;

  // O × fica visível em 2(3+4), para que a ordem da conta não seja uma surpresa.
  const vezes = ultimo === ")" || ultimo === "%" || (tecla === "(" && /[\d,]/.test(ultimo)) ? "×" : "";
  if (tecla === "(") return `${texto}${vezes}(`;

  const numero = texto.match(/[\d,]*$/)[0];
  if (tecla === ",") {
    if (numero.includes(",")) return texto;
    return texto + vezes + (numero ? "," : "0,");
  }
  return (numero === "0" ? texto.slice(0, -1) : texto) + vezes + tecla;
}

// teclas: algarismos , + − × ÷ ( ) % = "apagar" "limpar"
export function pressionar(estado, tecla) {
  const { base, texto, antes } = estado;
  if (tecla === "limpar") return INICIO;

  if (tecla === "apagar") {
    if (antes) return { ...INICIO, ...antes };
    return texto ? { ...INICIO, base, texto: texto.slice(0, -1) } : INICIO;
  }

  if (tecla === "=") {
    if (!texto) return estado;
    try {
      const valor = avaliar(texto, base?.valor);
      return { ...INICIO, base: { valor, texto: escrever(valor) }, antes: { base, texto } };
    } catch (erro) {
      return { ...estado, erro: erro.message };
    }
  }

  const outraConta = !texto && /[\d,(]/.test(tecla);
  const novaBase = outraConta ? null : base;
  const novo = acrescentar(texto, tecla, Boolean(novaBase));
  if (novo.length > MAXIMO_DE_CARACTERES) {
    return { ...estado, erro: `A conta pode ter no máximo ${MAXIMO_DE_CARACTERES} caracteres.` };
  }
  // Tecla sem efeito logo após o "=": o resultado continua na tela.
  if (novo === texto && novaBase === base) return { ...estado, erro: "" };
  return { ...INICIO, base: novaBase, texto: novo };
}

export function mostrar({ base, texto, antes, erro }) {
  const conta = (c) => (c.base?.texto ?? "") + c.texto;
  if (antes) return { conta: `${conta(antes)} =`, resultado: base.texto, erro };
  const atual = conta({ base, texto });
  return { conta: atual, resultado: atual ? "" : "0", erro };
}
