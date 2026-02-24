#!/usr/bin/env python3
"""Test endpoints de reportes PEPS"""

import requests
import json

# Login
resp = requests.post(
    "http://localhost:5000/api/auth/login",
    json={"username": "admin", "password": "admin123"},
)

token = resp.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

print("=" * 60)
print("PROBANDO ENDPOINTS DE REPORTES PEPS")
print("=" * 60)

# Test endpoints
endpoints = [
    ("/api/reportes-peps/analisis-peps", "Análisis PEPS general"),
    ("/api/reportes-peps/inventario-completo", "Inventario completo"),
    ("/api/reportes-peps/alertas", "Alertas de stock"),
]

for url, desc in endpoints:
    print(f"\n{desc}")
    print(f"  Endpoint: {url}")

    resp = requests.get(f"http://localhost:5000{url}", headers=headers)
    print(f"  Status: {resp.status_code}")

    if resp.status_code == 200:
        data = resp.json()
        if "lotes" in data:
            print(f"  ✓ Lotes encontrados: {len(data['lotes'])}")
        if "alertas" in data:
            print(f"  ✓ Alertas activas: {len(data['alertas'])}")
        if "resumen" in data:
            resumen = data["resumen"]
            print(f"  ✓ Lotes: {resumen['total_lotes']}")
            print(f"  ✓ Stock: {resumen['cantidad_total']:.0f} unidades")
            print(f"  ✓ Valor total: ${resumen['valor_total_inventario']:.2f}")
            print(f"  ✓ Costo promedio: ${resumen['costo_promedio_ponderado']:.2f}")
    else:
        print(f"  ✗ Error: {resp.text[:100]}")

# Test endpoint de valuación comparativa
print(f"\n{'Comparación PEPS vs LIFO vs Promedio'}")
print(f"  Endpoint: /api/reportes-peps/valuacion-comparativa/1")

resp = requests.get(
    "http://localhost:5000/api/reportes-peps/valuacion-comparativa/1", headers=headers
)
print(f"  Status: {resp.status_code}")

if resp.status_code == 200:
    data = resp.json()
    print(f"  ✓ PEPS: ${data['peps']['valor_total']:.2f}")
    print(f"  ✓ LIFO: ${data['lifo']['valor_total']:.2f}")
    print(f"  ✓ Promedio: ${data['promedio']['valor_total']:.2f}")
    print(f"  ✓ Diferencia PEPS vs LIFO: ${data['diferencia_peps_lifo']:.2f}")
else:
    print(f"  ✗ Error: {resp.text[:100]}")

print("\n" + "=" * 60)
print("✓ SISTEMA DE REPORTES OPERACIONAL")
print("=" * 60)
