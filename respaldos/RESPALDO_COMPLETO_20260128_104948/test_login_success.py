#!/usr/bin/env python
"""Test login con contraseña nueva"""

import requests
import json
import time

print("Esperando 2 segundos para que el servidor esté listo...")
time.sleep(2)

try:
    print("\n=== PROBANDO LOGIN ===")
    r = requests.post(
        "http://localhost:5000/api/auth/login",
        json={"username": "admin", "password": "admin123"},
    )

    print(f"Status: {r.status_code}")
    data = r.json()

    if r.status_code == 200:
        print("\n✅ LOGIN EXITOSO!")
        print(f"Usuario: {data.get('usuario', {}).get('username')}")
        print(f"Nombre: {data.get('usuario', {}).get('nombre')}")
        print(f"Rol: {data.get('usuario', {}).get('rol')}")
        token = data.get("access_token", "")
        print(f"Token: {token[:50]}...")
        print(f"\n✓ Ingresa a http://localhost:5000 con:")
        print(f"  Usuario: admin")
        print(f"  Contraseña: admin123")
    else:
        print(f"❌ Error: {data}")

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback

    traceback.print_exc()
