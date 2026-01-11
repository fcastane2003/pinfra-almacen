#!/usr/bin/env python3
"""
Test de Headers Anti-Cache
Verificar que el servidor envía los headers correctos para evitar cache
"""

import requests
import json

# URL del endpoint de lotes
url = "http://localhost:5000/api/inventario/trazabilidad/lotes/65"

# Headers para autenticación
headers = {
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTczNjQyNDQ2MCwianRpIjoiYWZjMzg5ZWQtN2RlMS00MGE5LTlmZDctMTJmZjIxNDQzYjY4IiwidHlwZSI6ImFjY2VzcyIsInN1YiI6MSwiY3NyZl90b2tlbiI6ImZhOTA4Y2FmLWQyYzAtNGQyNi1hMzYyLWM0YzBmNDE5MzJiZSJ9.qK7MGMYP0VEZBxRU3IpSzg2iVmKDu90HPtPAH_w82Io"
}

print("\n" + "=" * 80)
print("TEST DE HEADERS ANTI-CACHE")
print("=" * 80)

print(f"\n[REQUEST] GET {url}")

try:
    response = requests.get(url, headers=headers)

    print(f"\n[RESPONSE] Status: {response.status_code}")

    # Verificar headers de cache
    print("\n[HEADERS DE CACHE]:")
    cache_headers = {
        "Cache-Control": response.headers.get("Cache-Control", "NO PRESENTE"),
        "Pragma": response.headers.get("Pragma", "NO PRESENTE"),
        "Expires": response.headers.get("Expires", "NO PRESENTE"),
    }

    for header, value in cache_headers.items():
        print(f"  {header}: {value}")

    # Verificar si los headers están presentes
    has_cache_control = "Cache-Control" in response.headers
    has_pragma = "Pragma" in response.headers
    has_expires = "Expires" in response.headers

    print("\n[VALIDACIÓN]:")
    if has_cache_control:
        print(f"  ✓ Cache-Control presente")
    else:
        print(f"  ✗ Cache-Control FALTANTE")

    if has_pragma:
        print(f"  ✓ Pragma presente")
    else:
        print(f"  ✗ Pragma FALTANTE")

    if has_expires:
        print(f"  ✓ Expires presente")
    else:
        print(f"  ✗ Expires FALTANTE")

    # Mostrar datos de respuesta
    print("\n[DATA]:")
    data = response.json()
    print(f"  Lotes disponibles: {len(data.get('lotes_disponibles', []))}")
    print(f"  Stock total: {data.get('total_stock_disponible')}")

    print("\n" + "=" * 80)
    if has_cache_control and has_pragma and has_expires:
        print("✓ HEADERS ANTI-CACHE FUNCIONANDO CORRECTAMENTE")
    else:
        print("✗ FALTA AGREGAR HEADERS ANTI-CACHE")
    print("=" * 80 + "\n")

except Exception as e:
    print(f"\n[ERROR] {e}")
    print("¿El servidor está corriendo en localhost:5000?")
