#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Validar que los endpoints de módulos funcionan correctamente
"""

import requests
import json

# Login
print("🔐 Autenticando...")
response = requests.post(
    "http://127.0.0.1:5000/api/auth/login",
    json={"username": "admin", "password": "admin123"},
    timeout=10,
)
data = response.json()
token = data.get("access_token", "")

if not token:
    print("❌ No se pudo obtener token")
    exit(1)

print("✅ Token obtenido")

headers = {"Authorization": f"Bearer {token}"}

# Test módulos principales
modules = ["compras", "requisiciones", "inventario", "usuarios", "reportes"]

print("\n📦 Validando acceso a módulos:\n")

for module in modules:
    try:
        response = requests.get(
            f"http://127.0.0.1:5000/{module}", headers=headers, timeout=5
        )
        if response.status_code in [200, 304]:
            print(
                f"✅ {module.upper():20} - Cargado correctamente (Status: {response.status_code})"
            )
        else:
            print(f"⚠️  {module.upper():20} - Status: {response.status_code}")
    except Exception as e:
        print(f"❌ {module.upper():20} - Error: {str(e)[:40]}")

print("\n✅ Validación completada")
