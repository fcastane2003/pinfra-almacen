#!/bin/bash
# Health check script para contenedores

echo "Verificando salud de los servicios..."

# Check API
echo -n "API: "
if curl -sf http://localhost:5000/health > /dev/null 2>&1; then
    echo "✅ OK"
else
    echo "❌ FAILED"
fi

# Check Database
echo -n "PostgreSQL: "
if pg_isready -h postgres -U pinfra -d pinfra_prod > /dev/null 2>&1; then
    echo "✅ OK"
else
    echo "❌ FAILED"
fi

# Check Redis
echo -n "Redis: "
if redis-cli -h redis ping > /dev/null 2>&1; then
    echo "✅ OK"
else
    echo "❌ FAILED"
fi

# Check Nginx
echo -n "Nginx: "
if curl -sf http://localhost/health > /dev/null 2>&1; then
    echo "✅ OK"
else
    echo "❌ FAILED"
fi

# Check Prometheus
echo -n "Prometheus: "
if curl -sf http://localhost:9090/-/healthy > /dev/null 2>&1; then
    echo "✅ OK"
else
    echo "❌ FAILED"
fi

# Check Grafana
echo -n "Grafana: "
if curl -sf http://localhost:3000/api/health > /dev/null 2>&1; then
    echo "✅ OK"
else
    echo "❌ FAILED"
fi

echo "Health check completado."
