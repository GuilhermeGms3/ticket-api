# ticket-api

API backend para gestao de tickets (help desk / suporte) com autenticacao JWT e CRUD completo.

## Stack

- FastAPI
- SQLAlchemy
- SQLite
- JWT (python-jose)
- Pytest

## Endpoints principais

- `GET /health`
- `POST /auth/register`
- `POST /auth/token`
- `POST /tickets`
- `GET /tickets`
- `GET /tickets/summary`
- `GET /tickets/{id}`
- `PATCH /tickets/{id}`
- `DELETE /tickets/{id}`

## Como executar

```bash
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Acesse a documentacao em:
- `http://127.0.0.1:8000/docs`

## Testes

```bash
pytest -q
```

## Roadmap

- Roles e permissoes (admin/agent/viewer)
- Filtros e paginacao
- Banco PostgreSQL com migracoes
- CI com GitHub Actions
