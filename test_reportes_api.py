#!/usr/bin/env python
"""Test directo de los endpoints del módulo reportes"""

import requests
import json
import time

time.sleep(2)

BASE_URL = "http://localhost:5000"

print("=" * 80)
print("PROBANDO ENDPOINTS DEL MÓDULO REPORTES")
print("=" * 80)

# Test 1: /api/requisiciones/
print("\n[1] GET /api/requisiciones/?page=1&per_page=5")
print("-" * 80)
try:
    r = requests.get(f"{BASE_URL}/api/requisiciones/?page=1&per_page=5", timeout=5)
    if r.status_code == 200:
        data = r.json()
        print(f"✓ Status: {r.status_code}")
        print(f"  Total: {data.get('total', 'N/A')}")
        print(f"  Items en respuesta: {len(data.get('data', []))}")
        if data.get("data"):
            item = data["data"][0]
            print(f"  Primer item keys: {list(item.keys())}")
            print(f"  Detalles: {len(item.get('detalles', []))} items")
            if item.get("detalles"):
                print(f"    Primer detalle: {item['detalles'][0]}")
    else:
        print(f"✗ Error {r.status_code}: {r.text[:200]}")
except Exception as e:
    print(f"✗ Exception: {e}")

# Test 2: /api/compras/facturas
print("\n[2] GET /api/compras/facturas?page=1&per_page=5")
print("-" * 80)
try:
    r = requests.get(f"{BASE_URL}/api/compras/facturas?page=1&per_page=5", timeout=5)
    if r.status_code == 200:
        data = r.json()
        print(f"✓ Status: {r.status_code}")
        print(f"  Total: {data.get('total', 'N/A')}")
        print(f"  Items en respuesta: {len(data.get('data', []))}")
    else:
        print(f"✗ Error {r.status_code}: {r.text[:200]}")
except Exception as e:
    print(f"✗ Exception: {e}")

# Test 3: /api/compras/ordenes
print("\n[3] GET /api/compras/ordenes?page=1&per_page=5")
print("-" * 80)
try:
    r = requests.get(f"{BASE_URL}/api/compras/ordenes?page=1&per_page=5", timeout=5)
    if r.status_code == 200:
        data = r.json()
        print(f"✓ Status: {r.status_code}")
        print(f"  Total: {data.get('total', 'N/A')}")
        print(f"  Items en respuesta: {len(data.get('data', []))}")
    else:
        print(f"✗ Error {r.status_code}: {r.text[:200]}")
except Exception as e:
    print(f"✗ Exception: {e}")

# Test 4: /api/inventario/productos
print("\n[4] GET /api/inventario/productos?page=1&per_page=5")
print("-" * 80)
try:
    r = requests.get(
        f"{BASE_URL}/api/inventario/productos?page=1&per_page=5", timeout=5
    )
    if r.status_code == 200:
        data = r.json()
        print(f"✓ Status: {r.status_code}")
        print(f"  Total: {data.get('total', 'N/A')}")
        print(f"  Items en respuesta: {len(data.get('data', []))}")
    else:
        print(f"✗ Error {r.status_code}: {r.text[:200]}")
except Exception as e:
    print(f"✗ Exception: {e}")

print("\n" + "=" * 80)
