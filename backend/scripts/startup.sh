#!/bin/bash
set -e

echo "=== ShieldScan Backend Startup ==="

# Wait for PostgreSQL
echo "Waiting for PostgreSQL..."
while ! nc -z postgres 5432; do
    sleep 1
done
echo "PostgreSQL is ready."

# Wait for Redis
echo "Waiting for Redis..."
while ! nc -z redis 6379; do
    sleep 1
done
echo "Redis is ready."

# Run database migrations
echo "Running database migrations..."
cd /app
alembic upgrade head

# Seed demo user if in development
if [ "$ENVIRONMENT" = "development" ]; then
    echo "Seeding demo user..."
    python scripts/seed.py || true
fi

# Start the server
echo "Starting ShieldScan API server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
