#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test endpoints de compras
"""

import requests
import json

# Login
response = requests.post(
    "http://127.0.0.1:5000/api/auth/login",
    json={"username": "admin", "password": "admin123"},
    timeout=10,
)
data = response.json()
token = data.get("access_token", "")

headers = {"Authorization": f"Bearer {token}"}

# Test /ordenes
print("=== TESTING /api/compras/ordenes ===")
response = requests.get(
    "http://127.0.0.1:5000/api/compras/ordenes?page=1&per_page=10",
    headers=headers,
    timeout=10,
)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    print("✅ ORDENES OK")
    data = response.json()
    print(f'   Total items: {len(data.get("data", []))}')
else:
    print(f"❌ Error: {response.text[:300]}")

# Test /proveedores
print()
print("=== TESTING /api/compras/proveedores ===")
response = requests.get(
    "http://127.0.0.1:5000/api/compras/proveedores", headers=headers, timeout=10
)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    print("✅ PROVEEDORES OK")
    data = response.json()
    print(f'   Total items: {len(data.get("data", []))}')
else:
    print(f"❌ Error: {response.text[:300]}")
