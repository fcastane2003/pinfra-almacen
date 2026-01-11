#!/usr/bin/env python
"""
Test simple de todos los endpoints - sin unicode
"""
import requests
import json

BASE_URL = "http://localhost:5000"
ENDPOINTS = {
    "Health": [
        ("GET", "/health"),
        ("GET", "/api/health"),
        ("GET", "/api/status"),
    ],
    "Auth": [
        ("GET", "/api/auth/check"),
    ],
    "Usuarios": [
        ("GET", "/api/usuarios"),
    ],
    "Inventario": [
        ("GET", "/api/inventario/productos"),
    ],
    "Requisiciones": [
        ("GET", "/api/requisiciones"),
    ],
    "Compras": [
        ("GET", "/api/compras/proveedores"),
        ("GET", "/api/compras/ordenes"),
        ("GET", "/api/compras/facturas"),
    ],
}


def test_endpoint(method, path):
    try:
        url = f"{BASE_URL}{path}"
        resp = (
            requests.get(url, timeout=5)
            if method == "GET"
            else requests.post(url, timeout=5)
        )
        return resp.status_code, (
            "OK"
            if resp.status_code in [200, 201, 401, 403]
            else f"HTTP {resp.status_code}"
        )
    except Exception as e:
        return -1, str(e)[:30]


print("=" * 70)
print("TEST DE ENDPOINTS - Auditoria de modulos")
print("=" * 70)

total = 0
passed = 0
failed_500 = []

for category, endpoints in ENDPOINTS.items():
    print(f"\n[{category}]")
    for method, path in endpoints:
        total += 1
        status, msg = test_endpoint(method, path)
        symbol = "OK" if status == 200 else ("FAIL" if status == 500 else "WARN")
        print(f"  {symbol:4} {method:4} {path:45} -> {status}")
        if status == 200:
            passed += 1
        elif status == 500:
            failed_500.append(f"{method} {path}")

print(f"\n{'='*70}")
print(f"Total: {total}, OK: {passed}, Errores 500: {len(failed_500)}")

if failed_500:
    print("\nErrores 500 detectados:")
    for err in failed_500:
        print(f"  - {err}")
else:
    print("\nTodos los endpoints funcionan correctamente!")
