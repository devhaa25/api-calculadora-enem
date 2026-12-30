# API Calculadora do Ensino Médio

API em Python que resolve cálculos do ensino médio brasileiro e explica cada passo.

| Matéria | Cálculo disponível | Rota (POST) |
|---|---|---|
| Matemática | Função do 1º grau | `/matematica/primeiro-grau` |
| Matemática | Equação do 2º grau | `/matematica/segundo-grau` |
| Matemática | Progressão aritmética | `/matematica/pa` |
| Matemática | Progressão geométrica | `/matematica/pg` |
| Matemática | Logaritmo | `/matematica/logaritmo` |
| Matemática | Equação exponencial | `/matematica/exponencial` |
| Matemática | Triângulo retângulo | `/matematica/triangulo-retangulo` |
| Matemática | Lei dos cossenos | `/matematica/lei-dos-cossenos` |
| Matemática | Lei dos senos | `/matematica/lei-dos-senos` |
| Matemática | Estatística | `/matematica/estatistica` |
| Física | Movimento uniformemente variado | `/fisica/muv` |
| Física | 2ª lei de Newton | `/fisica/segunda-lei-newton` |
| Física | Bloco com atrito, plano horizontal ou inclinado | `/fisica/bloco` |
| Física | Trabalho e potência | `/fisica/trabalho` |
| Física | Conservação da energia mecânica | `/fisica/energia-mecanica` |
| Física | Lei de Ohm e potência elétrica | `/fisica/lei-de-ohm` |
| Física | Associação de resistores | `/fisica/resistores` |
| Química | Massa molar | `/quimica/massa-molar` |
| Química | Balanceamento de equações | `/quimica/balanceamento` |
| Química | Estequiometria, limitante e rendimento | `/quimica/estequiometria` |
| Química | Concentração de soluções | `/quimica/concentracao` |
| Química | Diluição | `/quimica/diluicao` |
| Química | pH e pOH | `/quimica/ph` |
| Genética | Cruzamentos mendelianos | `/genetica/cruzamento` |
| Genética | Sistemas ABO e Rh | `/genetica/tipos-sanguineos` |
| Genética | Herança ligada ao sexo | `/genetica/ligada-ao-sexo` |
| Genética | Equilíbrio de Hardy-Weinberg | `/genetica/hardy-weinberg` |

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
