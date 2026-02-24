#!/bin/bash
# Script para construir y ejecutar Docker Compose

set -e

echo "[BUILD] Building Docker images..."

# Production build
docker-compose -f docker-compose.yml build --no-cache api
echo "[OK] Production build completed"

# Development build
docker-compose -f docker-compose.dev.yml build --no-cache api
echo "[OK] Development build completed"

echo "[SUCCESS] Build completed successfully!"
