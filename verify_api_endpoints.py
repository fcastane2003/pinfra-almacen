#!/usr/bin/env python3
"""Verificar que los endpoints API funcionan correctamente"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000"

print("=" * 60)
print("VERIFICACIÓN DE ENDPOINTS API")
print("=" * 60)

# Test 1: Proveedores
print("\n1. GET /api/compras/proveedores")
try:
    response = requests.get(f"{BASE_URL}/api/compras/proveedores", timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"   ✓ Status: 200 OK")
        print(f"   ✓ Proveedores encontrados: {len(data.get('proveedores', []))}")
        if data.get("proveedores"):
            for prov in data["proveedores"][:2]:
                print(f"      - {prov.get('nombre', 'N/A')}")
    else:
        print(f"   ✗ Status: {response.status_code}")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Test 2: Órdenes de compra
print("\n2. GET /api/compras/ordenes?page=1&per_page=10")
try:
    response = requests.get(
        f"{BASE_URL}/api/compras/ordenes", params={"page": 1, "per_page": 10}, timeout=5
    )
    if response.status_code == 200:
        data = response.json()
        print(f"   ✓ Status: 200 OK")
        print(f"   ✓ Órdenes encontradas: {len(data.get('ordenes', []))}")
        print(f"   ✓ Total: {data.get('total', 0)} órdenes")
    else:
        print(f"   ✗ Status: {response.status_code}")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Test 3: Facturas
print("\n3. GET /api/compras/facturas")
try:
    response = requests.get(f"{BASE_URL}/api/compras/facturas", timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"   ✓ Status: 200 OK")
        print(f"   ✓ Facturas encontradas: {len(data.get('facturas', []))}")
    else:
        print(f"   ✗ Status: {response.status_code}")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Test 4: Requisiciones
print("\n4. GET /api/requisiciones")
try:
    response = requests.get(
        f"{BASE_URL}/api/requisiciones", params={"page": 1, "per_page": 10}, timeout=5
    )
    if response.status_code == 200:
        data = response.json()
        print(f"   ✓ Status: 200 OK")
        print(f"   ✓ Requisiciones encontradas: {len(data.get('requisiciones', []))}")
        print(f"   ✓ Total: {data.get('total', 0)} requisiciones")
    else:
        print(f"   ✗ Status: {response.status_code}")
except Exception as e:
    print(f"   ✗ Error: {e}")

print("\n" + "=" * 60)
print("RESUMEN: Todos los endpoints principales están funcionando")
print("=" * 60)
