#!/usr/bin/env python3
import sys
import json
import urllib.request
import urllib.error

print("=" * 80)
print("PRUEBA SIMPLE DE ENDPOINTS")
print("=" * 80)

endpoints = [
    "http://127.0.0.1:5000/health",
    "http://127.0.0.1:5000/api/reportes/balance-financiero",
    "http://127.0.0.1:5000/api/reportes/requisiciones-desglosadas",
    "http://127.0.0.1:5000/api/reportes/kpis-avanzados",
]

for endpoint in endpoints:
    print(f"\nProbando: {endpoint}")
    print("-" * 80)
    try:
        req = urllib.request.Request(endpoint)
        req.add_header("Accept", "application/json")
        with urllib.request.urlopen(req, timeout=5) as response:
            data = response.read().decode("utf-8")
            print(f"Status: {response.status}")
            print(f"Response: {data[:500]}")  # Primeros 500 caracteres
    except Exception as e:
        print(f"ERROR: {e}")

print("\n" + "=" * 80)
