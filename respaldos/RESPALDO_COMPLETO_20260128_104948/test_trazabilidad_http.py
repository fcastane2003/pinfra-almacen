#!/usr/bin/env python3
"""
Test directo de la ruta trazabilidad
"""

import requests
import json

print("\n" + "=" * 80)
print("PRUEBA DE LA RUTA /api/inventario/productos/<id>/trazabilidad")
print("=" * 80 + "\n")

# URL base
BASE_URL = "http://localhost:5000"

# 1. Primero, hacer login
print("1. Haciendo login...")
try:
    # Intentar con credenciales comunes
    login_response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"username": "admin", "password": "admin"},
        timeout=5,
    )

    print(f"   Status: {login_response.status_code}")

    if login_response.status_code != 200:
        print(f"   Error: {login_response.text}")
        print("\n   Intentando sin auth...")
        # Algunos endpoints podrían estar sin protección
        test_url = f"{BASE_URL}/api/inventario/productos/1/trazabilidad"
    else:
        data = login_response.json()
        token = data.get("access_token")

        if not token:
            print("   No se obtuvo token")
            exit(1)

        print(f"   ✓ Login exitoso")

        # 2. Hacer llamada a trazabilidad
        print("\n2. Obteniendo trazabilidad del producto...")

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

        test_url = f"{BASE_URL}/api/inventario/productos/1/trazabilidad"
        traz_response = requests.get(test_url, headers=headers, timeout=5)

        print(f"   Status: {traz_response.status_code}")

        if traz_response.status_code == 200:
            data = traz_response.json()
            print(f"\n   ✓ Respuesta exitosa:")
            print(json.dumps(data, indent=2, ensure_ascii=False, default=str))
        else:
            print(f"   Error: {traz_response.text}")

except requests.exceptions.RequestException as e:
    print(f"   ✗ Error de conexión: {e}")
except Exception as e:
    print(f"   ✗ Error: {e}")
    import traceback

    traceback.print_exc()

print("\n" + "=" * 80)
