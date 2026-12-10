# Module 13 – JWT Login / Registration + Playwright

Front-end register/login on top of the Module 12 API. Passwords are hashed with bcrypt, tokens are JWTs, and CI runs Playwright before pushing an image to Docker Hub.

## What it does

- `POST /register` – Pydantic check, duplicate check, hash password, return JWT
- `POST /login` – good credentials → JWT, bad → 401
- `GET /register` / `GET /login` – HTML forms with client-side email + password checks
- JWT landed in `localStorage` as `jwt_token`
- Playwright: happy path + short password + wrong password
- GitHub Actions: Postgres tests → E2E → Docker Hub on `main`

## Layout

```
app/                  models, schemas, security, routers
templates/            index, register, login
static/css|js         auth styles + form logic
tests/unit|integration|e2e
.github/workflows/ci-cd.yml
Dockerfile / docker-compose.yml
REFLECTION.md
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium
cp .env.example .env
```

## Run

```bash
uvicorn main:app --reload
```

- Home: http://127.0.0.1:8000/
- Register: http://127.0.0.1:8000/register
- Login: http://127.0.0.1:8000/login
- Docs: http://127.0.0.1:8000/docs

Quick API smoke:

```bash
curl -s -X POST http://127.0.0.1:8000/register \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"password123"}'

curl -s -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"password123"}'
```

## Tests

```bash
source venv/bin/activate
pytest tests/unit tests/integration -v

# E2E – start the app first
uvicorn main:app --host 127.0.0.1 --port 8000
pytest tests/e2e -v -m e2e --no-cov --browser chromium
```

Postgres (optional, closer to CI):

```bash
docker compose up -d db
export DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/module13
pytest tests/integration -v -m integration
```

## Docker

```bash
docker compose up --build
```

## Docker Hub

Update this after your first green CI push:

**https://hub.docker.com/r/YOUR_DOCKERHUB_USERNAME/module13-fastapi**

```bash
docker pull YOUR_DOCKERHUB_USERNAME/module13-fastapi:latest
docker run --rm -p 8000:8000 \
  -e DATABASE_URL=sqlite:///./app.db \
  -e SECRET_KEY=local-run-secret \
  YOUR_DOCKERHUB_USERNAME/module13-fastapi:latest
```

## CI secrets

| Secret | What |
|--------|------|
| `DOCKERHUB_USERNAME` | Hub username |
| `DOCKERHUB_TOKEN` | Hub access token |

Workflow file: `.github/workflows/ci-cd.yml`

## Screenshots

Drop into `docs/screenshots/`:

1. Green Actions run
2. Playwright passing
3. Register + login pages in the browser

## Reflection

See `REFLECTION.md`.
