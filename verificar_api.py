#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Verificar que el API retorna los detalles correctamente
"""

import requests
import json

# Configuración
API_URL = "http://localhost:5000"
USUARIO_TEST = "user1"  # Credenciales de prueba
PASSWORD_TEST = "password123"

print("\n=== VERIFICAR API DE REQUISICIONES ===\n")

# Paso 1: Login para obtener token
print("[1] Obteniendo token de autenticación...")
try:
    login_response = requests.post(
        f"{API_URL}/login", json={"username": USUARIO_TEST, "password": PASSWORD_TEST}
    )
    if login_response.status_code != 200:
        print(f"  [ERROR] No se pudo loguear: {login_response.text}")
        exit(1)

    token = login_response.json().get("access_token")
    print(f"  [OK] Token obtenido")
except Exception as e:
    print(f"  [ERROR] {e}")
    exit(1)

# Paso 2: Obtener detalles de requisición 52 (debería tener detalles ahora)
print(f"\n[2] Obteniendo detalles de requisición 52...")
headers = {"Authorization": f"Bearer {token}"}

try:
    req_response = requests.get(f"{API_URL}/api/requisiciones/52", headers=headers)

    if req_response.status_code != 200:
        print(f"  [ERROR] Status {req_response.status_code}")
        print(f"  Response: {req_response.text}")
        exit(1)

    req_data = req_response.json()
    detalles = req_data.get("detalles", [])

    print(f"  ID: {req_data.get('id')}")
    print(f"  Número: {req_data.get('numero')}")
    print(f"  Detalles encontrados: {len(detalles)}")

    if len(detalles) > 0:
        print(f"  [✓✓✓] ÉXITO: Requisición 52 tiene {len(detalles)} detalles!")
        print(f"\n  Primeros 3 detalles:")
        for i, detalle in enumerate(detalles[:3], 1):
            print(
                f"    {i}. {detalle.get('producto', 'N/A')} - Cant: {detalle.get('cantidad_solicitada')}"
            )
    else:
        print(f"  [ERROR] Requisición 52 NO tiene detalles!")

except Exception as e:
    print(f"  [ERROR] {e}")
    exit(1)

print(f"\n[✓] Verificación completada")
