// Calculadora padrão e científica: lê e resolve a expressão, sem depender da tela.
// As contas usam frações de inteiros exatos, por isso 0,1 + 0,2 dá 0,3 e 1 ÷ 3 × 3 dá 1.
// Só o que é irracional (√2, sen 40°, log 2) é calculado com ponto flutuante: esses valores levam a marca "aprox".

const ALGARISMOS = 12;
const MAXIMO_DE_CARACTERES = 100;
const MAIOR_EXPOENTE = 99;
const OPERADORES = "+−×÷^";
const SOBRESCRITOS = "⁰¹²³⁴⁵⁶⁷⁸⁹";
// As partes de uma conta: funções, raízes com índice, ⁻¹, números e, por fim, qualquer outro sinal.
const PARTES = /Ans|(?:arc)?(?:sen|cos|tg)|log|ln|[⁰¹²³⁴⁵⁶⁷⁸⁹]*√|⁻¹|\d+(?:,\d*)?|,\d+|\S/g;
const FUNCAO = /^((arc)?(sen|cos|tg)|log|ln|.*√)$/;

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

/* ---------- contas da calculadora científica ---------- */

const ZERO = { n: 0n, d: 1n };
const UM = { n: 1n, d: 1n };
// Com 40 algarismos, as potências de π e de e não perdem precisão.
const PI = { n: 3141592653589793238462643383279502884197n, d: dez(39), aprox: true };
const E = { n: 2718281828459045235360287471352662497757n, d: dez(39), aprox: true };
// Limites para o navegador não travar.
const MAIOR_FATORIAL = 1000n;
const MAXIMO_DE_ALGARISMOS = 3000;

const GRANDE = "O resultado é grande demais para esta calculadora.";
const PEQUENO = "O resultado é pequeno demais para esta calculadora.";

const modulo = (n) => (n < 0n ? -n : n);
const oposto = (v) => ({ ...v, n: -v.n });
const inteiro = (n) => ({ n: BigInt(n), d: 1n });

// Os primeiros algarismos de um valor positivo, já arredondados, e a potência de dez do primeiro deles.
function algarismos({ n, d }, quantos) {
  // Divide n/d por 10^e.
  const reduzir = (e) => (e < 0 ? [n * dez(-e), d] : [n, d * dez(e)]);
  let expoente = String(n).length - String(d).length;
  const [cima, baixo] = reduzir(expoente);
  if (cima < baixo) expoente--;
  const [a, b] = reduzir(expoente - quantos + 1);
  const digitos = String((2n * a + b) / (2n * b));
  // 9,99… arredondado para 10 ganha um algarismo.
  return digitos.length > quantos ? [digitos.slice(0, quantos), expoente + 1] : [digitos, expoente];
}

function doDecimal(digitos, expoente) {
  return expoente < 0 ? fracao(BigInt(digitos), dez(-expoente)) : inteiro(BigInt(digitos) * dez(expoente));
}

// Frações enormes ficam só com os 40 primeiros algarismos.
function encurtar(valor) {
  const tamanho = String(valor.n).length + String(valor.d).length;
  if (valor.n === 0n || tamanho <= (valor.aprox ? 100 : MAXIMO_DE_ALGARISMOS)) return valor;
  const [digitos, expoente] = algarismos({ n: modulo(valor.n), d: valor.d }, 40);
  const curto = { ...doDecimal(digitos, expoente - 39), aprox: true };
  return valor.n < 0n ? oposto(curto) : curto;
}

// Tira o ruído do ponto flutuante: √2 × √2 daria 2,0000000000000004 e passa a ser 2.
function ajustar(valor) {
  if (valor.n === 0n) return ZERO;
  if (!valor.aprox) return encurtar(valor);
  const { n, d } = valor;
  const proximo = (2n * modulo(n) + d) / (2n * d);
  if (proximo && proximo < dez(12) && modulo(modulo(n) - proximo * d) * dez(14) <= modulo(n)) {
    return inteiro(n < 0n ? -proximo : proximo);
  }
  return encurtar(valor);
}

function calcular(sinal, a, b) {
  const valor = { ...CONTAS[sinal](a, b), aprox: a.aprox || b.aprox };
  if (valor.aprox && (sinal === "+" || sinal === "−")) {
    // Uma diferença muito menor que as parcelas é só o arredondamento delas: √2 − √2 é 0.
    const sobra = modulo(valor.n) * dez(14);
    if ([a, b].some((p) => sobra * p.d <= modulo(p.n) * valor.d)) return ZERO;
  }
  return ajustar(valor);
}

// Do valor exato para o ponto flutuante e de volta.
function flutuante(valor) {
  if (valor.n === 0n) return 0;
  const [digitos, expoente] = algarismos({ n: modulo(valor.n), d: valor.d }, 17);
  const numero = Number(`${digitos}e${expoente - 16}`);
  if (numero === Infinity) throw new Error(GRANDE);
  if (numero === 0) throw new Error(PEQUENO);
  return valor.n < 0n ? -numero : numero;
}

function doFlutuante(numero) {
  if (!Number.isFinite(numero)) throw new Error(GRANDE);
  if (numero === 0) return ZERO;
  const [digitos, expoente] = Math.abs(numero).toExponential(16).split("e");
  const valor = { ...doDecimal(digitos.replace(".", ""), expoente - 16), aprox: true };
  return ajustar(numero < 0 ? oposto(valor) : valor);
}

function logaritmo(v, base) {
  if (v.n <= 0n) throw new Error("O logaritmo só existe para números maiores que zero.");
  const divisor = base === 10 ? Math.LN10 : 1;
  // Perto de 1, a conta parte de v − 1 para não perder algarismos.
  if (2n * v.n > v.d && 2n * v.n < 3n * v.d) {
    return doFlutuante(Math.log1p(flutuante(calcular("−", v, UM))) / divisor);
  }
  const [digitos, expoente] = algarismos(v, 17);
  const mantissa = Number(`${digitos}e-16`);
  return doFlutuante(base === 10 ? Math.log10(mantissa) + expoente : Math.log(mantissa) + expoente * Math.LN10);
}

// Raiz exata de um inteiro, pelo método de Newton, ou null quando ela não é inteira.
function raizInteira(n, indice) {
  if (n < 2n) return n;
  const bits = n.toString(2).length;
  if (indice >= bits) return null;
  const k = BigInt(indice);
  let raiz = 1n << BigInt(Math.ceil(bits / indice));
  for (;;) {
    const proxima = ((k - 1n) * raiz + n / raiz ** (k - 1n)) / k;
    if (proxima >= raiz) break;
    raiz = proxima;
  }
  return raiz ** k === n ? raiz : null;
}

function raizExata({ n, d, aprox }, indice) {
  if (aprox) return null;
  const cima = raizInteira(n, indice);
  const baixo = cima === null ? null : raizInteira(d, indice);
  return baixo === null ? null : { n: cima, d: baixo };
}

function raiz(v, indice) {
  if (v.n < 0n) {
    if (indice % 2) return oposto(raiz(oposto(v), indice));
    const nome = indice === 2 ? "quadrada" : `de índice ${indice}`;
    throw new Error(`A raiz ${nome} de um número negativo não existe nos números reais.`);
  }
  const exata = raizExata(v, indice);
  if (exata) return exata;
  const numero = flutuante(v);
  if (indice === 2) return doFlutuante(Math.sqrt(numero));
  return doFlutuante(indice === 3 ? Math.cbrt(numero) : numero ** (1 / indice));
}

function potenciaInteira(base, expoente) {
  if (expoente < 0n) return potenciaInteira(CONTAS["÷"](UM, base), -expoente);
  let [total, fator] = [UM, base];
  for (let e = expoente; e; e >>= 1n) {
    const vezes = (a, b) => encurtar({ n: a.n * b.n, d: a.d * b.d, aprox: a.aprox || b.aprox });
    if (e & 1n) total = vezes(total, fator);
    if (e > 1n) fator = vezes(fator, fator);
  }
  return ajustar(total);
}

function potencia(base, expoente) {
  if (base.n === 0n) {
    if (expoente.n === 0n) {
      throw new Error("0⁰ é uma indeterminação: todo x⁰ dá 1, mas todo 0ˣ dá 0, e não há como escolher um valor.");
    }
    if (expoente.n < 0n) throw new Error("Zero não pode ter expoente negativo, porque isso seria dividir por zero.");
    return ZERO;
  }
  if (base.n < 0n && expoente.d !== 1n) {
    throw new Error("Um número negativo só pode ter expoente inteiro. Para uma raiz, use a tecla ⁿ√.");
  }
  // Antes da conta, o tamanho do resultado: 9^9^9 teria 369 milhões de algarismos.
  const positiva = { ...base, n: modulo(base.n) };
  if (positiva.n !== positiva.d) {
    const tamanho = flutuante(expoente) * flutuante(logaritmo(positiva, 10));
    if (Math.abs(tamanho) > MAXIMO_DE_ALGARISMOS) throw new Error(tamanho > 0 ? GRANDE : PEQUENO);
  }
  // b^2,5 = b² × b^0,5: a parte inteira do expoente é exata.
  const resto = ((expoente.n % expoente.d) + expoente.d) % expoente.d;
  const total = potenciaInteira(base, (expoente.n - resto) / expoente.d);
  if (!resto) return total;
  const exata = !expoente.aprox && expoente.d <= 1000n ? raizExata(base, Number(expoente.d)) : null;
  const parte = exata
    ? potenciaInteira(exata, resto)
    : doFlutuante(flutuante(base) ** flutuante({ n: resto, d: expoente.d }));
  return calcular("×", total, parte);
}

function fatorial({ n, d }) {
  if (n < 0n || d !== 1n) throw new Error("O fatorial só existe para números naturais: 0, 1, 2, 3…");
  if (n > MAIOR_FATORIAL) throw new Error(`Esta calculadora faz fatoriais só até ${MAIOR_FATORIAL}!.`);
  let total = 1n;
  for (let i = 2n; i <= n; i++) total *= i;
  return inteiro(total);
}

const GRAUS_POR_RADIANO = calcular("÷", inteiro(180), PI);

const emGraus = (angulo, graus) => (graus ? angulo : calcular("×", angulo, GRAUS_POR_RADIANO));

// Leva o ângulo ao primeiro quadrante com contas exatas. Só os ângulos de 0°, 30° e 90° têm seno racional ali.
function seno(angulo) {
  const volta = 360n * angulo.d;
  let g = fracao(((angulo.n % volta) + volta) % volta, angulo.d);
  const negativo = g.n >= 180n * g.d;
  if (negativo) g = CONTAS["−"](g, inteiro(180));
  if (g.n > 90n * g.d) g = CONTAS["−"](inteiro(180), g);
  const exato = g.d === 1n ? { 0: ZERO, 30: { n: 1n, d: 2n }, 90: UM }[g.n] : null;
  const radianos = (v) => (flutuante(v) * Math.PI) / 180;
  const valor = exato ?? doFlutuante(
    g.n > 45n * g.d ? Math.cos(radianos(CONTAS["−"](inteiro(90), g))) : Math.sin(radianos(g)),
  );
  return negativo ? oposto(valor) : valor;
}

const cosseno = (angulo) => seno(calcular("+", angulo, inteiro(90)));

function tangente(angulo) {
  const cos = cosseno(angulo);
  if (cos.n === 0n) {
    throw new Error("A tangente não existe em 90°, em 270° e nos ângulos equivalentes, porque neles o cosseno é zero.");
  }
  return calcular("÷", seno(angulo), cos);
}

function arco(nome, v, graus) {
  let angulo;
  if (nome === "arctg") angulo = Math.atan(flutuante(v));
  else {
    if (modulo(v.n) > v.d) {
      const funcao = nome === "arcsen" ? "seno" : "cosseno";
      throw new Error(`O ${nome} só existe para números de −1 a 1, porque o ${funcao} nunca sai desse intervalo.`);
    }
    // 1 − v e 1 + v são exatos, e a tangente do ângulo sai deles sem perder algarismos.
    const [menos, mais] = [CONTAS["−"](UM, v), CONTAS["+"](UM, v)].map(flutuante);
    angulo = nome === "arcsen"
      ? Math.atan2(flutuante(v), Math.sqrt(menos) * Math.sqrt(mais))
      : 2 * Math.atan2(Math.sqrt(menos), Math.sqrt(mais));
  }
  return doFlutuante(graus ? angulo * (180 / Math.PI) : angulo);
}

function aplicar(nome, v, graus) {
  if (nome === "log") return logaritmo(v, 10);
  if (nome === "ln") return logaritmo(v, Math.E);
  if (nome.endsWith("√")) {
    const indice = [...nome.slice(0, -1)].map((c) => SOBRESCRITOS.indexOf(c)).join("");
    return raiz(v, Number(indice || 2));
  }
  if (nome.startsWith("arc")) return arco(nome, v, graus);
  return { sen: seno, cos: cosseno, tg: tangente }[nome](emGraus(v, graus));
}

/* ---------- leitura da conta ---------- */

const POSFIXOS = {
  "%": (v) => calcular("÷", v, inteiro(100)),
  "²": (v) => potencia(v, inteiro(2)),
  "⁻¹": (v) => calcular("÷", UM, v),
  "!": fatorial,
};

// inicial é o resultado exato da conta anterior, quando a expressão continua a partir dele.
// graus diz a unidade dos ângulos, e ans é o valor da tecla Ans.
export function avaliar(texto, inicial, { graus = true, ans = null } = {}) {
  const partes = texto.match(PARTES) ?? [];
  if (inicial) partes.unshift(inicial);
  let i = 0;

  function soma() {
    let total = produto();
    while (partes[i] === "+" || partes[i] === "−") total = calcular(partes[i++], total, produto());
    return total;
  }

  function produto() {
    let total = comSinal();
    while (partes[i] === "×" || partes[i] === "÷") total = calcular(partes[i++], total, comSinal());
    return total;
  }

  // O sinal vem depois da potência, por isso −3² é −9. No expoente, 2^3^2 é 2^(3^2).
  function comSinal() {
    if (partes[i] === "−") {
      i++;
      return oposto(comSinal());
    }
    let valor = termo();
    while (Object.hasOwn(POSFIXOS, partes[i])) valor = POSFIXOS[partes[i++]](valor);
    if (partes[i] !== "^") return valor;
    i++;
    return potencia(valor, comSinal());
  }

  function termo() {
    const parte = partes[i++];
    if (parte === undefined) throw new Error("A conta está incompleta: falta um número no final.");
    if (typeof parte === "object") return parte;
    if (/\d/.test(parte)) return lerDecimal(parte);
    if (parte === "π") return PI;
    if (parte === "e") return E;
    if (parte === "Ans") {
      if (!ans) throw new Error("Ainda não há um resultado anterior para a tecla Ans.");
      return ans;
    }
    // sen(30)² eleva o seno; sem parênteses, sen 30 + 1 é o seno de 30, mais 1.
    if (FUNCAO.test(parte)) return aplicar(parte, partes[i] === "(" ? termo() : comSinal(), graus);
    if (parte === "(") {
      const valor = soma();
      if (partes[i] === undefined) throw new Error("Falta fechar um parêntese.");
      if (partes[i++] !== ")") throw new Error("Falta um sinal entre dois números.");
      return valor;
    }
    if (parte === "|") {
      const valor = soma();
      if (partes[i++] !== "|") throw new Error("Falta fechar o módulo com outra barra: |x|.");
      return { ...valor, n: modulo(valor.n) };
    }
    if (parte === ")" || Object.hasOwn(POSFIXOS, parte) || OPERADORES.includes(parte)) {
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
  let [digitos, expoente] = algarismos({ n: modulo(n), d }, ALGARISMOS);
  digitos = digitos.replace(/0+$/, "");

  if (Math.abs(expoente) > MAIOR_EXPOENTE) {
    throw new Error(`O resultado é ${expoente > 0 ? "grande" : "pequeno"} demais para esta calculadora.`);
  }
  const comVirgula = (inteira, decimal) => sinal + inteira + (decimal && `,${decimal}`);
  if (expoente >= ALGARISMOS || expoente < -6) {
    const elevado = String(expoente).replace(/./g, (c) => (c === "-" ? "⁻" : SOBRESCRITOS[c]));
    return `${comVirgula(digitos[0], digitos.slice(1))}×10${elevado}`;
  }
  if (expoente < 0) return comVirgula("0", "0".repeat(-expoente - 1) + digitos);
  digitos = digitos.padEnd(expoente + 1, "0");
  return comVirgula(digitos.slice(0, expoente + 1), digitos.slice(expoente + 1));
}

/* ---------- digitação ---------- */

// base: resultado { valor, texto } de onde a conta continua; texto: o que foi digitado depois dela.
// antes: a conta que acabou de ser resolvida, enquanto nada mais foi digitado. ans: o último resultado exato.
export const INICIO = { base: null, texto: "", antes: null, erro: "", ans: null };

// Teclas que começam um número (depois de outro, o × aparece) e o que cada uma escreve.
const PREFIXOS = {
  sen: "sen(", cos: "cos(", tg: "tg(", arcsen: "arcsen(", arccos: "arccos(", arctg: "arctg(",
  log: "log(", ln: "ln(", "√": "√(", "10ˣ": "10^", "eˣ": "e^", "π": "π", e: "e", Ans: "Ans",
};

// O texto termina em um valor completo? O que falta fechar?
function situacao(texto, temBase) {
  let valor = temBase;
  const abertos = [];
  let anterior = "";
  for (const parte of texto.match(PARTES) ?? []) {
    if (parte === "|" && valor && abertos.at(-1) === "|") abertos.pop();
    else if (parte === "(" || parte === "|") {
      abertos.push(FUNCAO.test(anterior) ? "função" : parte);
      valor = false;
    } else {
      if (parte === ")") abertos.pop();
      valor = !OPERADORES.includes(parte) && !FUNCAO.test(parte);
    }
    anterior = parte;
  }
  return { valor, abertos };
}

// No "=", o parêntese que a própria tecla da função abriu é fechado sozinho.
function fechar(texto, temBase) {
  const { valor, abertos } = situacao(texto, temBase);
  if (!valor) return texto;
  while (abertos.at(-1) === "função" && abertos.pop()) texto += ")";
  return texto;
}

function raizComIndice(texto) {
  const numero = texto.match(/[\d,]*$/)[0];
  if (!/^\d{1,3}$/.test(numero) || Number(numero) < 2) {
    throw new Error("Digite antes o índice da raiz, de 2 a 999. Para a raiz quarta de 16: 4, ⁿ√, 16.");
  }
  const indice = numero.replace(/\d/g, (c) => SOBRESCRITOS[c]);
  return `${texto.slice(0, -numero.length)}${indice}√(`;
}

function acrescentar(texto, tecla, temBase) {
  const ultimo = texto.at(-1) ?? (temBase ? ")" : "");
  const { valor, abertos } = situacao(texto, temBase);
  if (tecla === "ⁿ√") return raizComIndice(texto);

  if (["^", "²", "⁻¹"].includes(tecla) && /[²¹]$/.test(texto)) {
    throw new Error("Para elevar uma potência a outro expoente, use parênteses: (2²)^3.");
  }
  if (["²", "⁻¹", "!"].includes(tecla)) {
    if (!valor) throw new Error("Digite primeiro o número e depois esta tecla.");
    if (tecla === "!" && ultimo === "!") throw new Error("Para o fatorial de um fatorial, use parênteses: (3!)!.");
    return texto + tecla;
  }
  if (OPERADORES.includes(tecla)) {
    if (tecla === "−" && (!ultimo || "(×÷^".includes(ultimo) || (ultimo === "|" && !valor))) return texto + tecla;
    // Um operador logo após outro corrige o anterior.
    const semOperador = texto.replace(/[+−×÷^]+$/, "");
    return situacao(semOperador, temBase).valor ? semOperador + tecla : texto;
  }
  if (tecla === ")" || tecla === "%") return texto + tecla;

  // O × fica visível em 2(3+4), para que a ordem da conta não seja uma surpresa.
  if (tecla === "|" && valor && abertos.at(-1) === "|") return `${texto}|`;
  if (tecla === "(" || tecla === "|" || PREFIXOS[tecla]) {
    return `${texto}${valor ? "×" : ""}${PREFIXOS[tecla] ?? tecla}`;
  }

  const numero = texto.match(/[\d,]*$/)[0];
  const vezes = valor && !numero ? "×" : "";
  if (tecla === ",") {
    if (numero.includes(",")) return texto;
    return texto + vezes + (numero ? "," : "0,");
  }
  return (numero === "0" ? texto.slice(0, -1) : texto) + vezes + tecla;
}

// Apaga a última tecla: "sen(" e "Ans" saem inteiros.
const apagar = (texto) => texto.replace(/((arc)?(sen|cos|tg)\(|(log|ln)\(|[⁰¹²³⁴⁵⁶⁷⁸⁹]*√\(|Ans|⁻¹|.)$/, "");

// teclas: algarismos , + − × ÷ ( ) % ^ ² ⁻¹ ! | ⁿ√ = "apagar" "limpar" e as de PREFIXOS
export function pressionar(estado, tecla, { graus = true } = {}) {
  const { base, texto, antes, ans } = estado;
  const vazio = { ...INICIO, ans };
  if (tecla === "limpar") return vazio;

  if (tecla === "apagar") {
    if (antes) return { ...vazio, ...antes };
    return texto ? { ...vazio, base, texto: apagar(texto) } : vazio;
  }

  if (tecla === "=") {
    if (!texto) return estado;
    try {
      const completo = fechar(texto, Boolean(base));
      const valor = avaliar(completo, base?.valor, { graus, ans });
      return { ...INICIO, base: { valor, texto: escrever(valor) }, antes: { base, texto: completo, ans }, ans: valor };
    } catch (erro) {
      return { ...estado, erro: erro.message };
    }
  }

  const outraConta = !texto && (/^[\d,(|]$/.test(tecla) || PREFIXOS[tecla]);
  const novaBase = outraConta ? null : base;
  let novo;
  try {
    novo = acrescentar(texto, tecla, Boolean(novaBase));
  } catch (erro) {
    return { ...estado, erro: erro.message };
  }
  if (novo.length > MAXIMO_DE_CARACTERES) {
    return { ...estado, erro: `A conta pode ter no máximo ${MAXIMO_DE_CARACTERES} caracteres.` };
  }
  // Tecla sem efeito logo após o "=": o resultado continua na tela.
  if (novo === texto && novaBase === base) return { ...estado, erro: "" };
  return { ...vazio, base: novaBase, texto: novo };
}

export function mostrar({ base, texto, antes, erro }) {
  const conta = (c) => {
    const inicio = c.base?.texto ?? "";
    // Elevar o resultado −3 ao quadrado é (−3)², e não −3².
    return (/^[\^²⁻!]/.test(c.texto) && /[−×]/.test(inicio) ? `(${inicio})` : inicio) + c.texto;
  };
  if (antes) return { conta: `${conta(antes)} =`, resultado: base.texto, erro };
  const atual = conta({ base, texto });
  return { conta: atual, resultado: atual ? "" : "0", erro };
}
