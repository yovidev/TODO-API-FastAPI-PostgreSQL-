#!/usr/bin/env bash
set -e

echo "Esperando a la base de datos..."

# Esperar usando netcat (más confiable)
while ! nc -z db 5432; do
  sleep 2
done

echo "DB ok"

# Pequeña pausa adicional
sleep 2

# Ejecutar migraciones
echo "Ejecutando migraciones..."
alembic upgrade head

# Iniciar la aplicación (SIN exec - para que se mantenga en foreground)
echo "Iniciando aplicación..."
uvicorn app.main:app --host 0.0.0.0 --port 8000