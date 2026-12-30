# API Calculadora do Ensino Médio

API em Python que resolve cálculos do ensino médio brasileiro e explica cada passo.

**Acesse:** https://api-calculadora-ensino-medio.vercel.app/

São 179 cálculos. As rotas seguem o formato `POST /materia/calculo` e estão documentadas em `/docs`.

Os grupos seguem os subtítulos dos objetos de conhecimento da matriz de referência do ENEM. A tela inicial também tem uma calculadora simples e um conversor de números e unidades.

### Matemática

- **Conhecimentos numéricos:** MMC e MDC, Fatoração e divisores, Regra de três simples, Regra de três composta, Divisão proporcional, Porcentagem, Aumentos e descontos, Juros simples e compostos, Progressão aritmética (PA), Progressão geométrica (PG), Análise combinatória, Operações com conjuntos, Diagrama de Venn
- **Conhecimentos geométricos:** Geometria plana, Geometria espacial, Polígonos regulares, Relação de Euler, Escala, Ângulos, Setor circular, Simetria no plano, Teorema de Tales, Semelhança de triângulos, Triângulo retângulo, Relações métricas no triângulo retângulo, Lei dos cossenos, Lei dos senos
- **Conhecimentos de estatística e probabilidade:** Estatística, Tabela de frequências, Média ponderada, Probabilidade, Probabilidade binomial
- **Conhecimentos algébricos:** Função do 1º grau, Equação do 2º grau, Inequação do 1º grau, Inequação do 2º grau, Equação modular, Equação exponencial, Logaritmo, Função racional, Divisão de polinômios, Raízes de um polinômio, Ciclo trigonométrico, Funções seno e cosseno
- **Conhecimentos algébricos/geométricos:** Geometria analítica, Distância de ponto a reta, Posição entre duas retas, Paralela e perpendicular por um ponto, Circunferência, Sistema linear
- **Fora da matriz do ENEM:** Operações com matrizes, Determinante e inversa, Binômio de Newton, Cônicas, Operações com complexos, Módulo e forma trigonométrica

### Física

- **Conhecimentos básicos e fundamentais:** Notação científica, Soma de vetores, Decomposição de um vetor
- **O movimento, o equilíbrio e a descoberta de leis físicas:** Velocidade média, Encontro de dois móveis, Movimento uniformemente variado, Lançamentos, Movimento circular uniforme, Força centrípeta, 2ª lei de Newton, Bloco com atrito, Força elástica, Quantidade de movimento, Impulso, Colisões, Centro de massa, Equilíbrio de uma alavanca, Densidade, Pressão, Pressão de um líquido, Empuxo, Prensa hidráulica
- **Energia, trabalho e potência:** Trabalho e potência, Energia cinética, Energia potencial gravitacional, Energia potencial elástica, Conservação da energia
- **A Mecânica e o funcionamento do Universo:** Gravitação universal, Gravidade e peso, Leis de Kepler
- **Fenômenos Elétricos e Magnéticos:** Corrente elétrica, Lei de Ohm e potência, Resistência de um fio, Associação de resistores, Gerador elétrico real, Consumo de energia elétrica, Lei de Coulomb, Campo elétrico, Potencial elétrico, Capacitor, Associação de capacitores, Força magnética em uma carga, Força magnética em um fio, Campo magnético de um fio, Indução eletromagnética, Transformador
- **Oscilações, ondas, óptica e radiação:** Equação fundamental das ondas, Pêndulo simples e massa-mola, Cordas e tubos sonoros, Nível sonoro (decibéis), Efeito Doppler, Refração, Espelhos esféricos e lentes, Energia do fóton
- **O calor e os fenômenos térmicos:** Calor sensível, Capacidade térmica, Calor latente, Equilíbrio térmico, Condução de calor, Dilatação linear, Lei geral dos gases, 1ª lei da termodinâmica, Máquinas térmicas

### Química

- **Transformações químicas:** Partículas do átomo, Distribuição eletrônica, Massa atômica, Equação de Clapeyron, Volume molar dos gases, Mistura gasosa
- **Representação das transformações químicas:** Massa molar e composição percentual, Massa, mol e partículas, Fórmula mínima e molecular, Balanceamento de equações, Estequiometria
- **Materiais, suas propriedades e usos:** Fórmula de compostos iônicos
- **Água:** Solubilidade, Concentração de soluções, Porcentagem em massa: título e pureza, Diluição, Mistura de soluções, Titulação ácido-base, Ebulioscopia e crioscopia, Pressão osmótica
- **Transformações químicas e energia:** Termoquímica, Entalpia por energias de ligação, Lei de Hess, Número de oxidação (NOX), Pilhas, Eletrólise (lei de Faraday), Meia-vida, Emissões alfa e beta
- **Dinâmica das transformações químicas:** Velocidade média da reação, Lei da velocidade, Energia de ativação
- **Transformação Química e Equilíbrio:** Equilíbrio químico (Kc), Constante de ionização (Ostwald), pH e pOH, Hidrólise de sais, Produto de solubilidade (Kps)
- **Compostos de Carbono:** Compostos orgânicos, Grau de polimerização
- **Relações da Química com as tecnologias, a sociedade e o meio ambiente:** Partes por milhão (ppm)
- **Energias químicas no cotidiano:** Comparação de combustíveis

### Genética

- **Moléculas, células e tecidos:** Mitose e meiose, Regra de Chargaff, Transcrição e tradução, PCR, Teste de paternidade
- **Hereditariedade e diversidade da vida:** Tipos de gametas, Leis de Mendel, Probabilidade na descendência, Risco de doença recessiva, Dominância incompleta, codominância e letais, Alelos múltiplos (coelhos), Sistemas ABO e Rh, Interação gênica, Herança quantitativa, Ligação gênica e permutação, Mapa gênico, Herança ligada ao sexo, Influenciada pelo sexo e restrita ao Y, Hardy-Weinberg, Mutação gênica

## Testes

```bash
pytest
```
