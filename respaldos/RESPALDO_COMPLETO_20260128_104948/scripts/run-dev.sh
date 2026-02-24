#!/bin/bash
# Script para ejecutar ambiente de desarrollo

set -e

echo "[RUN] Starting development environment..."

docker-compose -f docker-compose.dev.yml up

echo "[STOP] Development environment stopped"
