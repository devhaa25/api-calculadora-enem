# API Calculadora do Ensino Médio

API em Python que resolve cálculos do ensino médio brasileiro e explica cada passo.

**Acesse:** https://api-calculadora-ensino-medio.vercel.app/

São 135 cálculos. As rotas seguem o formato `POST /materia/calculo` e estão documentadas em `/docs`.

### Matemática

- **Funções e equações:** Função do 1º grau, Equação do 2º grau, Equação exponencial, Logaritmo, Inequação do 1º grau, Inequação do 2º grau, Equação modular
- **Sequências:** Progressão aritmética (PA), Progressão geométrica (PG)
- **Trigonometria:** Triângulo retângulo, Lei dos cossenos, Lei dos senos, Ciclo trigonométrico, Funções seno e cosseno
- **Geometria:** Geometria plana, Geometria espacial, Geometria analítica, Polígonos regulares, Setor circular, Distância de ponto a reta, Posição entre duas retas, Circunferência, Cônicas
- **Matrizes e sistemas:** Operações com matrizes, Determinante e inversa, Sistema linear
- **Contagem e probabilidade:** Análise combinatória, Probabilidade, Probabilidade binomial, Probabilidade de eventos, Binômio de Newton
- **Estatística e finanças:** Estatística, Juros simples e compostos, Aumentos e descontos, Média ponderada
- **Aritmética e proporção:** MMC e MDC, Regra de três simples, Regra de três composta
- **Conjuntos:** Operações com conjuntos, Diagrama de Venn
- **Polinômios e complexos:** Divisão de polinômios, Raízes de um polinômio, Operações com complexos, Módulo e forma trigonométrica

### Física

- **Mecânica:** Movimento uniformemente variado, 2ª lei de Newton, Bloco com atrito, Trabalho e potência, Conservação da energia, Velocidade média, Quantidade de movimento, Impulso, Força elástica, Gravitação universal, Lançamentos, Movimento circular uniforme, Colisões, Equilíbrio de uma alavanca, Encontro de dois móveis, Pêndulo simples e massa-mola
- **Hidrostática:** Densidade, Pressão, Pressão de um líquido, Empuxo, Prensa hidráulica
- **Termologia:** Calor sensível, Calor latente, Dilatação linear, Lei geral dos gases, Escalas de temperatura, Equilíbrio térmico, 1ª lei da termodinâmica, Máquinas térmicas, Condução de calor
- **Óptica e ondas:** Equação fundamental das ondas, Espelhos esféricos e lentes, Refração, Nível sonoro (decibéis)
- **Eletricidade:** Lei de Ohm e potência, Associação de resistores, Lei de Coulomb, Campo elétrico, Potencial elétrico, Consumo de energia elétrica, Gerador elétrico real, Capacitor
- **Magnetismo:** Força magnética em uma carga, Força magnética em um fio, Campo magnético de um fio, Indução eletromagnética, Transformador

### Química

- **Substâncias e reações:** Massa molar, Balanceamento de equações, Estequiometria, Número de oxidação (NOX), Massa, mol e partículas, Composição percentual, Fórmula mínima e molecular
- **Soluções:** Concentração de soluções, Diluição, pH e pOH, Ebulioscopia e crioscopia, Pressão osmótica, Mistura de soluções, Titulação ácido-base, Produto de solubilidade (Kps), Constante de ionização (Ostwald)
- **Gases:** Equação de Clapeyron
- **Reações:** Velocidade média da reação, Termoquímica, Lei da velocidade, Equilíbrio químico (Kc), Entalpia por energias de ligação, Lei de Hess
- **Eletroquímica:** Eletrólise (lei de Faraday), Pilhas
- **Radioatividade:** Meia-vida, Emissões alfa e beta
- **Estrutura atômica:** Partículas do átomo, Distribuição eletrônica

### Genética

- **Leis de Mendel:** Leis de Mendel, Dominância incompleta, codominância e letais, Tipos de gametas, Probabilidade na descendência, Alelos múltiplos (coelhos)
- **Interação e ligação:** Interação gênica, Ligação gênica e permutação, Mapa gênico, Herança quantitativa
- **Grupos sanguíneos e sexo:** Sistemas ABO e Rh, Herança ligada ao sexo, Influenciada pelo sexo e restrita ao Y
- **Populações:** Hardy-Weinberg
- **DNA e proteínas:** Transcrição e tradução, Regra de Chargaff

## Como rodar

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Abra http://127.0.0.1:8000 para usar a calculadora. A documentação da API fica em http://127.0.0.1:8000/docs.

## Exemplo

```bash
curl -X POST http://127.0.0.1:8000/fisica/muv \
  -H "Content-Type: application/json" \
  -d '{"v0": 0, "a": 4, "t": 5}'
```

## Testes

```bash
pytest
```
