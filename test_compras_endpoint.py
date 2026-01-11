#!/usr/bin/env python3
"""
Test del endpoint de compras
"""
import requests
import json

BASE_URL = "http://127.0.0.1:5000"

print("=" * 70)
print("PRUEBA DE ENDPOINT DE COMPRAS")
print("=" * 70)

# Paso 1: Login
print("\n1. Iniciando sesión...")
login_data = {"username": "admin", "password": "admin123"}
r = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
print(f"   Status: {r.status_code}")

if r.status_code == 200:
    token = r.json().get("access_token")
    print(f"   Token obtenido: {token[:20]}...")

    # Paso 2: Llamar al endpoint
    print("\n2. Llamando a GET /api/compras/ordenes...")
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(
        f"{BASE_URL}/api/compras/ordenes?page=1&per_page=10", headers=headers
    )
    print(f"   Status: {r.status_code}")
    print(f"   Response: {r.text}")

    if r.status_code == 200:
        data = r.json()
        print(f"\n   ✅ SUCCESS")
        print(f"   - Total órdenes: {data.get('total')}")
        print(f"   - Páginas: {data.get('pages')}")
        print(f"   - Órdenes en página: {len(data.get('data', []))}")
        if data.get("data"):
            print(f"   - Primera orden: {data['data'][0]}")
    else:
        print(f"\n   ❌ ERROR {r.status_code}")
        try:
            error_data = r.json()
            print(f"   Error: {error_data}")
        except:
            print(f"   Body: {r.text}")
else:
    print(f"   ❌ Error en login: {r.text}")

print("\n" + "=" * 70)
