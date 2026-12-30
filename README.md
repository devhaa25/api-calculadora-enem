# API Calculadora do Ensino Médio

API em Python que resolve cálculos do ensino médio brasileiro e explica cada passo.

São 85 cálculos. As rotas seguem o formato `POST /materia/calculo` e estão documentadas em `/docs`.

### Matemática

- **Funções e equações:** Função do 1º grau, Equação do 2º grau, Equação exponencial, Logaritmo
- **Sequências:** Progressão aritmética (PA), Progressão geométrica (PG)
- **Trigonometria:** Triângulo retângulo, Lei dos cossenos, Lei dos senos
- **Geometria:** Geometria plana, Geometria espacial, Geometria analítica
- **Matrizes e sistemas:** Operações com matrizes, Determinante e inversa, Sistema linear
- **Contagem e probabilidade:** Análise combinatória, Probabilidade, Probabilidade binomial
- **Estatística e finanças:** Estatística, Juros simples e compostos, Aumentos e descontos

### Física

- **Mecânica:** Movimento uniformemente variado, 2ª lei de Newton, Bloco com atrito, Trabalho e potência, Conservação da energia, Velocidade média, Quantidade de movimento, Impulso, Força elástica, Gravitação universal, Lançamentos, Movimento circular uniforme, Colisões
- **Hidrostática:** Densidade, Pressão, Pressão de um líquido, Empuxo, Prensa hidráulica
- **Termologia:** Calor sensível, Calor latente, Dilatação linear, Lei geral dos gases, Escalas de temperatura, Equilíbrio térmico, 1ª lei da termodinâmica, Máquinas térmicas
- **Óptica e ondas:** Equação fundamental das ondas, Espelhos esféricos e lentes, Refração
- **Eletricidade:** Lei de Ohm e potência, Associação de resistores, Lei de Coulomb, Campo elétrico, Potencial elétrico, Consumo de energia elétrica
- **Magnetismo:** Força magnética em uma carga, Força magnética em um fio, Campo magnético de um fio

### Química

- **Substâncias e reações:** Massa molar, Balanceamento de equações, Estequiometria, Número de oxidação (NOX)
- **Soluções:** Concentração de soluções, Diluição, pH e pOH, Ebulioscopia e crioscopia, Pressão osmótica, Mistura de soluções
- **Gases:** Equação de Clapeyron
- **Reações:** Velocidade média da reação, Termoquímica, Lei da velocidade, Equilíbrio químico (Kc)
- **Eletroquímica:** Eletrólise (lei de Faraday), Pilhas
- **Radioatividade:** Meia-vida

### Genética

- **Leis de Mendel:** Leis de Mendel, Dominância incompleta, codominância e letais
- **Interação e ligação:** Interação gênica, Ligação gênica e permutação, Mapa gênico
- **Grupos sanguíneos e sexo:** Sistemas ABO e Rh, Herança ligada ao sexo
- **Populações:** Hardy-Weinberg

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

## Publicação

O projeto está pronto para a Vercel, que executa o `app` de `app/main.py` e entrega a interface pela própria rede. A versão do Python fica em `.python-version`.

1. Em https://vercel.com/new, entre com o GitHub e importe este repositório.
2. Mantenha a pasta raiz e o tipo de projeto (FastAPI) detectados e clique em **Deploy**.

Depois disso, cada `git push` na `main` publica uma versão nova.
