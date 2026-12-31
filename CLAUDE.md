# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.
# Regras 
Não commite e explique tudo como um tutor 
## Projeto

API (FastAPI) de cálculos do **ensino médio brasileiro**, em quatro módulos: Matemática, Física, Química e Genética. Todo cálculo devolve a explicação de como foi feito. Não incluir conteúdo de nível superior.

Código, mensagens e documentação são em português.

## Comandos

```bash
.venv/bin/pip install -r requirements-dev.txt      # dependências
.venv/bin/uvicorn app.main:app --reload            # servidor; documentação em /docs
.venv/bin/pytest                                   # todos os testes
.venv/bin/pytest tests/test_fisica.py::test_duas_solucoes   # um teste
```

## Arquitetura

Cada matéria é um pacote em `app/` com `rotas.py` (modelos de entrada e rotas HTTP) e um arquivo por cálculo. Os arquivos de cálculo não conhecem HTTP: expõem `resolver(...)`, que devolve uma `Resposta`, e por isso são testados diretamente.

- `app/comum/modelos.py`: `Resposta` é o formato único das quatro matérias, para que uma só interface sirva a todas. Os textos são para o aluno; `valores` traz os dados sem formatação. `Numero` é o tipo para entradas numéricas (rejeita NaN, infinito e valores acima de 1e12).
- Erros de conteúdo são lançados como `ErroCalculo`, com mensagem voltada ao aluno. `app/main.py` converte esses erros e os de validação em HTTP 422 no formato `{"erro": "..."}`.
- Os `passos` são montados junto com a conta, com os valores informados. Use `numero()` e `par()` de `app/comum/formato.py` para o padrão brasileiro (vírgula decimal, parênteses nos negativos).
- Fórmulas de produto e quociente (`F = k·q₁·q₂/d²`) não precisam de função própria: basta uma `Relacao` em `relacoes.py` da matéria, e `app/comum/relacoes.py` isola a grandeza que falta e escreve os passos.
- `app/comum/registro.py` cria rotas a partir das relações ou da assinatura anotada da função (`registrar`). Prefira isso a escrever modelos de entrada à mão.
- Nunca use `eval` nem `sympify` com texto do usuário. Fórmulas químicas são lidas por `app/quimica/formula.py`.

- A interface fica em `app/web/` (HTML, CSS e JavaScript puros, sem build) e é servida pela própria API em `/`. Os formulários são montados a partir de `calculos.json`; `tests/test_web.py` garante que ele corresponda às rotas e que todo exemplo funcione. Um campo com `quando` só aparece para certas opções de outro campo, um com `linha_propria` ocupa a linha inteira, e `modelo` é a fórmula mostrada acima dos campos, com a sintaxe explicada em `app/web/modelo.js`. `botoes`, em um campo de escolha, são opções que ficam em botões ao lado da lista. `por_opcao` troca o título, o subtítulo e a instrução conforme a opção escolhida. Com `na_formula`, os números são digitados na própria fórmula, sem caixas abaixo (`app/web/preencher.js`). Um campo com `simbolo` pode ser o valor procurado: o aluno digita um nome (`x`, `oi`), a tela envia o campo vazio e `app/web/variavel.js` troca o símbolo pelo nome na resposta. Nos textos da API, ` / ` com espaços é desenhado como fração empilhada (`app/web/formula.js`), e frações só de números (`1/4`) também; unidades ficam sem espaços (`m/s`).

- **Modelo simples** (`"formato": "simples"` em `calculos.json`), para conceitos diretos como MDC e MMC: subtítulo com uma definição de uma frase por conceito (`introducao`), um espaço por número nas listas (`itens`, desenhado por `app/web/lista.js`), sem a caixa de fórmula (a regra de três é exceção: em `proporcao.js`, a fórmula é o próprio formulário e a incógnita aceita qualquer nome; `{variavel}` na instrução mostra esse nome; a divisão proporcional, em `divisao.js`, segue a mesma ideia), um resultado e uma fórmula por linha (a tela corta o texto da API em cada `; ` fora de parênteses, colchetes e chaves) e sem a linha “Dados”.

- **Gráficos** (2º grau, conjuntos, geometria, triângulos e estatística) são SVG puro, feitos no navegador e mostrados abaixo do resultado: as contas ficam em `app/web/desenhos.js`, testadas com node, e o desenho em `graficos.js`, que liga cada rota ao seu gráfico e, em `GENERICOS`, ao desenho com letras mostrado antes da conta.

- **Gráficos de funções:** `app/web/funcoes.js` calcula janela, curvas e pontos de cada rota de Conhecimentos algébricos e algébricos/geométricos, das cônicas e dos complexos (no plano cartesiano, com a mesma escala nos dois eixos), e `desenharFuncao`, em `graficos.js`, desenha todas. Para uma função nova, basta uma entrada em `FUNCOES`. Polinômios são digitados com um espaço por coeficiente (`"tipo": "polinomio"`, `polinomio.js`); na divisão, a chave é só um desenho acima dos campos, com D(x) no dividendo e d(x) no divisor.

- **Tela inicial e modo escuro:** as cores são variáveis no começo de `estilo.css`, trocadas em `[data-tema="escuro"]`; use sempre as variáveis, para um desenho novo funcionar nos dois modos. `tema.js` guarda a escolha no navegador. `descricao`, em cada matéria de `calculos.json`, é a frase do cartão.

- **Desenhos por matéria:** `graficos_fisica.js`, `graficos_quimica.js` e `graficos_genetica.js` exportam `FUNCOES` (gráficos em eixos, montados com as peças de `plano.js`), `DESENHOS` (SVG próprio, com os ajudantes de `svg.js`) e `GENERICOS` (desenho com letras, antes da conta). Cada um tem o seu `tests/test_graficos_<matéria>.py`, que confere com node valores conhecidos e textos fora do quadro ou sobrepostos.

- **Matrizes:** o tipo `par_de_matrizes` (`grades.js`) põe A e B lado a lado, com o sinal da operação, e ajusta os tamanhos que precisam combinar. `valores.matriz` e `valores.nome_matriz` são desenhados no resultado (`A + B = (…)`).

- **Arredondamento e π:** a API devolve os valores com 6 algarismos ou mais; quem arredonda para 2 casas e mostra o aviso é a tela (`app/web/arredondar.js`). Um resultado com π vem em `resultado`, e o mesmo em decimal, em `resultado_decimal` (use `em_pi`, de `app/matematica/texto.py`). `modelo` e `exemplos` podem ter opções aninhadas, uma escolha dentro de outra.

- O `grupo` de cada cálculo é um subtítulo dos objetos de conhecimento da matriz do ENEM (ou “Fora da matriz do ENEM”), e o das relações deve ser igual ao de `calculos.json`. As conversões da tela inicial rodam só no navegador: a conta fica em `conversoes.js` e a tela, em `conversor.js`. No menu lateral, cada grupo é uma pasta (`<details>`, em `abrir`, de `app.js`), e só uma fica aberta por vez. `nomes_curtos`, em cada matéria de `calculos.json`, encurta o nome só no menu; `grupo` continua com o nome do ENEM.

- A publicação é na Vercel (`vercel.json`, `.python-version`). Só o `requirements.txt` é instalado lá: dependência de produção não pode ficar apenas no `requirements-dev.txt`. O servidor não guarda arquivos entre chamadas.

Depois da rota, incluir o cálculo em `app/web/calculos.json`.

Para um cálculo novo: criar o arquivo com `resolver`, adicionar a rota em `rotas.py` da matéria e testar com exercícios de resposta conhecida.
