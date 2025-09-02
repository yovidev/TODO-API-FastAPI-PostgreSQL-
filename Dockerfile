FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y build-essential libpq-dev netcat-openbsd && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

EXPOSE 8000

# Ejecutar migraciones y luego iniciar la app
CMD bash -c "while ! nc -z db 5432; do sleep 2; done; sleep 2; alembic upgrade head; uvicorn app.main:app --host 0.0.0.0 --port 8000"