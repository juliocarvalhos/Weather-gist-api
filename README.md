# Weather Gist API

API que consulta o clima atual e a previsão dos próximos dias de uma cidade via **OpenWeatherMap** e publica um comentário formatado em um **GitHub Gist**.

---

## Pré-requisitos

- Python 3.11+
- Docker e Docker Compose (opcional)

---

## Como obter as credenciais

### OpenWeatherMap API Key
1. Crie uma conta em [openweathermap.org](https://openweathermap.org)
2. Acesse **API keys** no painel e copie (ou gere) sua chave

### GitHub Token
1. Acesse **Settings → Developer settings → Personal access tokens → Tokens (classic)**
2. Gere um novo token com o escopo **`gist`**

### Gist ID
1. Crie um Gist em [gist.github.com](https://gist.github.com)
2. O ID é a parte final da URL: `https://gist.github.com/<user>/<GIST_ID>`

---

## Configuração

```bash
cp .env.example .env
```

Edite o `.env` com suas credenciais:

```env
OPENWEATHER_API_KEY=sua_chave_openweathermap
GITHUB_TOKEN=seu_github_token_classico
GIST_ID=id_do_seu_gist
```

---

## Execução local

```bash
# Instalar dependências
pip install -r requirements.txt

# Iniciar o servidor
python run.py
```

A API estará disponível em `http://localhost:8000`.

---

## Execução com Docker

```bash
docker compose up
```

A API estará disponível em `http://localhost:8000`.

---

## Uso da API

### Endpoint

```
GET /weather?city={cidade}[&gist_id={gist_id}]
```

| Parâmetro | Obrigatório | Descrição |
|-----------|-------------|-----------|
| `city`    | Sim         | Nome da cidade |
| `gist_id` | Não         | ID do Gist (usa `GIST_ID` do `.env` como padrão) |

### Exemplos com curl

```bash
# Usando o Gist ID configurado no .env
curl "http://localhost:8000/weather?city=São Paulo"

# Especificando um Gist ID diferente
curl "http://localhost:8000/weather?city=London&gist_id=abc123"
```

### Resposta de sucesso (200)

```json
{
  "comment": "28°C e nublado em São Paulo em 26/02. Média para os próximos dias: 27°C em 27/02, 25°C em 28/02, 26°C em 1/03, 29°C em 2/03 e 30°C em 3/03.",
  "comment_url": "https://gist.github.com/...",
  "city": "São Paulo",
  "country": "BR"
}
```

### Erros

| Código | Causa |
|--------|-------|
| 404    | Cidade não encontrada |
| 422    | Parâmetro `city` ausente |
| 500    | API key inválida |

### Documentação interativa (Swagger UI)

```
http://localhost:8000/docs
```

---

## Testes

```bash
# Instalar dependências de desenvolvimento
pip install -r requirements-dev.txt

# Rodar todos os testes
pytest tests/ -v

# Com relatório de cobertura
pytest tests/ --cov=sdk --cov=app --cov-report=term-missing
```

---
