#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test simple de autenticación"""

import requests
import json

BASE_URL = "http://localhost:5000"

print("=" * 70)
print("1. Verificando servidor...")
print("=" * 70)
resp = requests.get(f"{BASE_URL}/health", timeout=5)
print(f"  Status: {resp.status_code}")
print(f"  Response: {resp.text[:200]}")

print("\n" + "=" * 70)
print("2. Intentando login...")
print("=" * 70)
data = {"username": "admin", "password": "admin123"}
print(f"  Enviando: {json.dumps(data, indent=2)}")
resp = requests.post(f"{BASE_URL}/api/auth/login", json=data, timeout=5)
print(f"  Status: {resp.status_code}")
print(f"  Response: {resp.text[:200]}")

if resp.status_code == 200:
    token = resp.json().get("access_token")
    print(f"  Token obtenido: {token[:20]}...")

    print("\n" + "=" * 70)
    print("3. Probando endpoint protegido (estado)...")
    print("=" * 70)
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(
        f"{BASE_URL}/api/exportacion/estado", headers=headers, timeout=5
    )
    print(f"  Status: {resp.status_code}")
    print(f"  Response: {resp.text[:200]}")

    print("\n" + "=" * 70)
    print("4. Probando descarga PDF...")
    print("=" * 70)
    resp = requests.get(
        f"{BASE_URL}/api/exportacion/inventario/pdf", headers=headers, timeout=5
    )
    print(f"  Status: {resp.status_code}")
    if resp.status_code != 200:
        print(f"  Response: {resp.text[:200]}")
    else:
        print(f"  Content-Type: {resp.headers.get('content-type')}")
        print(f"  Size: {len(resp.content)} bytes")
