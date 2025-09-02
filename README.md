# TODO API (FastAPI + PostgreSQL)

API REST para administrar tareas (TODOs) con autenticación JWT, SQLAlchemy asíncrono, Alembic, Docker y tests básicos.

## Endpoints
- `POST /tasks`
- `GET /tasks` (filtros: `status=pending|completed`, `search`, paginación `limit`, `offset`)
- `GET /tasks/{id}`
- `PUT /tasks/{id}`
- `DELETE /tasks/{id}`

## Bonus incluido
- `/auth/register` y `/auth/login` con JWT
- Alembic migraciones
- Docker Compose
- Logging básico
- Tests con pytest/httpx

## Arranque rápido (Docker)
```bash
cp .env.example .env
docker compose up --build
# API -> http://localhost:8000
# Docs -> http://localhost:8000/docs
```
El contenedor espera la DB y ejecuta `alembic upgrade head` automáticamente.

## Local (sin Docker)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

## Notas de diseño
- **Concurrencia**: endpoints async + SQLAlchemy async, pool pre_ping, límites `limit/offset`.
- **Volumen de datos**: índices en (`user_id`, `status`, `created_at`), ordenación por `created_at desc`, búsqueda `ILIKE` por título.
- **Seguridad**: JWT, hash de contraseñas (bcrypt), scoping por `user_id` en todas las consultas.
- **Errores**: handlers consistentes para 401/404/422.
- **Migraciones**: script inicial `0001_init.py`, `alembic/env.py` lee `DATABASE_URL` de `.env`.
- **Pruebas**: smoke tests de auth y CRUD.

## Ejemplos rápidos
```bash
# Registrar
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"me@example.com","password":"secret123"}'

# Login
TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"me@example.com","password":"secret123"}' | jq -r .access_token)

# Crear tarea
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"title":"Comprar leche","description":"desnatada"}'
```

¡Listo para entregar!
