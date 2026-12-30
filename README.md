# API Calculadora do Ensino Médio

API em Python que resolve cálculos do ensino médio brasileiro e explica cada passo.

| Matéria | Cálculo disponível | Rota (POST) |
|---|---|---|
| Matemática | Equação do 2º grau | `/matematica/segundo-grau` |
| Física | Movimento uniformemente variado | `/fisica/muv` |
| Química | Massa molar | `/quimica/massa-molar` |
| Genética | Cruzamentos mendelianos | `/genetica/cruzamento` |

## Como rodar

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Abra http://127.0.0.1:8000/docs para testar as rotas pelo navegador.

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
