#!/usr/bin/env python
"""Test script to verify login endpoint is working"""

import requests
import json
import time

print("Esperando 3 segundos para que el servidor esté listo...")
time.sleep(3)

try:
    print("\n=== PROBANDO LOGIN ===")
    r = requests.post(
        "http://localhost:5000/api/auth/login",
        json={"username": "admin", "password": "admin"},
    )

    print(f"Status: {r.status_code}")
    data = r.json()

    if r.status_code == 200:
        print("✅ LOGIN EXITOSO")
        print(f"Usuario: {data.get('usuario', {}).get('username')}")
        print(f"Token: {data.get('access_token', 'N/A')[:50]}...")
    else:
        print(f"❌ Error: {data}")

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback

    traceback.print_exc()
