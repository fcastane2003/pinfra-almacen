#!/bin/bash
# Script para ejecutar ambiente de producción

set -e

echo "[RUN] Starting production environment..."

# Crear directorios necesarios
mkdir -p logs/nginx

# Ejecutar servicios
docker-compose -f docker-compose.yml up -d

echo "Esperando que los servicios inicien..."
sleep 10

# Verificar salud
echo "Verificando servicios..."
docker-compose -f docker-compose.yml ps

echo "[OK] Production environment started!"
echo ""
echo "Accesos:"
echo "  API: http://localhost:5000"
echo "  Nginx: http://localhost:80"
echo "  PostgreSQL: localhost:5432"
echo "  Redis: localhost:6379"
echo "  Prometheus: http://localhost:9090"
echo "  Grafana: http://localhost:3000 (admin/admin123)"
