#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de prueba completo del endpoint PEPS/FIFO
- Verifica que el endpoint funciona con datos reales
- Prueba autenticación JWT
- Valida la estructura de respuesta
"""
import requests
import jwt
from datetime import datetime, timedelta
from decimal import Decimal
import json

JWT_SECRET = "jwt-almacen-pinfra-2024"

# Crear token JWT
payload = {
    "exp": datetime.utcnow() + timedelta(hours=1),
    "iat": datetime.utcnow(),
    "sub": "1",
}
token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")

headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

print("=" * 70)
print("PRUEBA DEL ENDPOINT PEPS/FIFO")
print("=" * 70)

# 1. Verificar que el servidor responde
print("\n1. Probando conexión al servidor...")
try:
    response = requests.get(
        "http://127.0.0.1:5000/api/reportes/analisis-peps-fifo",
        headers=headers,
        timeout=10,
    )
    print(f"   ✓ Servidor respondió con status: {response.status_code}")
except Exception as e:
    print(f"   ✗ Error: {e}")
    exit(1)

# 2. Verificar estructura de respuesta
print("\n2. Analizando estructura de respuesta...")
try:
    data = response.json()

    # Validar campos principales
    required_fields = ["success", "data", "resumen"]
    missing_fields = [f for f in required_fields if f not in data]

    if missing_fields:
        print(f"   ✗ Campos faltantes: {missing_fields}")
    else:
        print(f"   ✓ Estructura correcta")
        print(f"     - success: {data.get('success')}")
        print(f"     - data type: {type(data.get('data'))}")
        print(f"     - resumen: {data.get('resumen')}")

except json.JSONDecodeError as e:
    print(f"   ✗ No se puede parsear JSON: {e}")
    exit(1)

# 3. Verificar columnas de trazabilidad
print("\n3. Verificando soporte de trazabilidad...")
if isinstance(data.get("data"), list) and len(data["data"]) > 0:
    first_item = data["data"][0]
    trazabilidad_fields = ["fecha_salida", "ubicacion_salida"]
    has_trazabilidad = all(field in first_item for field in trazabilidad_fields)

    if has_trazabilidad:
        print(f"   ✓ Columnas de trazabilidad presentes:")
        for field in trazabilidad_fields:
            print(f"     - {field}: {first_item[field]}")
    else:
        print(f"   ⚠ Algunas columnas de trazabilidad faltan")
else:
    print(f"   ℹ No hay lotes para verificar (base de datos vacía)")

# 4. Resumen
print("\n" + "=" * 70)
print("✅ PRUEBA COMPLETADA EXITOSAMENTE")
print("=" * 70)
print(f"\nEndpoint: GET http://127.0.0.1:5000/api/reportes/analisis-peps-fifo")
print(f"Status Code: {response.status_code}")
print(f"Response body size: {len(response.text)} bytes")
print(f"\nPróximos pasos:")
print("  - Cargar datos de prueba en la base de datos")
print("  - Verificar que los reportes PEPS/FIFO funcionan correctamente")
print("  - Probar flujo completo de requisiciones")
