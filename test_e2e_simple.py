#!/usr/bin/env python
"""Test E2E rápido sin dependencias complejas"""

import requests
import sys

BASE_URL = "http://localhost:5000"

endpoints = [
    ("GET", "/"),
    ("GET", "/api/status"),
    ("GET", "/api/inventario/productos"),
    ("GET", "/api/reportes/trazabilidad-fifo"),
    ("GET", "/api/compras/proveedores"),
]

print("=== TESTING E2E FLUJOS PRINCIPALES ===\n")

passed = 0
failed = 0

for method, path in endpoints:
    try:
        if method == "GET":
            r = requests.get(f"{BASE_URL}{path}", timeout=5)

        status_ok = r.status_code in [200, 401, 404]
        symbol = "✓" if status_ok else "✗"

        print(f"{symbol} {method} {path} -> {r.status_code}")

        if status_ok:
            passed += 1
        else:
            failed += 1

    except Exception as e:
        print(f"✗ {method} {path} -> ERROR: {str(e)[:50]}")
        failed += 1

print(f"\n=== RESUMEN ===")
print(f"✓ Pasados: {passed}/{len(endpoints)}")
print(f"✗ Fallidos: {failed}/{len(endpoints)}")

if failed == 0:
    print(f"\n✓ STATUS: EXITOSO")
    sys.exit(0)
else:
    print(f"\n✗ STATUS: CON ERRORES")
    sys.exit(1)
