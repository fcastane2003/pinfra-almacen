#!/usr/bin/env python3
"""
Test de la ruta de trazabilidad del producto
"""

import requests
import json

# Datos de login
LOGIN_URL = "http://localhost:5000/api/auth/login"
TRAZABILIDAD_URL = "http://localhost:5000/api/inventario/productos/{}/trazabilidad"

# Credenciales
username = "admin"
password = "admin"

try:
    # 1. Login
    print("=" * 80)
    print("1. Intentando login...")
    print("=" * 80)

    login_response = requests.post(
        LOGIN_URL, json={"username": username, "password": password}
    )
    print(f"Status: {login_response.status_code}")

    if login_response.status_code != 200:
        print("Error en login")
        print(login_response.text)
        exit(1)

    login_data = login_response.json()
    token = login_data.get("access_token")

    if not token:
        print("No se obtuvo token")
        exit(1)

    print(f"✓ Login exitoso. Token obtenido.")

    # 2. Obtener trazabilidad de un producto (ID 1)
    print("\n" + "=" * 80)
    print("2. Obteniendo trazabilidad del producto ID 1...")
    print("=" * 80)

    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    producto_id = 1
    trazabilidad_response = requests.get(
        TRAZABILIDAD_URL.format(producto_id), headers=headers
    )

    print(f"Status: {trazabilidad_response.status_code}")

    if trazabilidad_response.status_code == 200:
        data = trazabilidad_response.json()
        print("\n✓ Respuesta obtenida exitosamente:")
        print(json.dumps(data, indent=2, ensure_ascii=False, default=str))
    else:
        print(f"Error: {trazabilidad_response.text}")

    # 3. Probar con producto que tiene requisiciones
    print("\n" + "=" * 80)
    print("3. Probando con productos diferentes...")
    print("=" * 80)

    for pid in [1, 2, 5, 10]:
        traz = requests.get(TRAZABILIDAD_URL.format(pid), headers=headers)

        if traz.status_code == 200:
            data = traz.json()
            print(f"\nProducto ID {pid} ({data['nombre_producto']}):")
            print(f"  - Total entregado: {data['total_entregado']}")
            print(f"  - # Requisiciones: {data['cantidad_requisiciones']}")
        else:
            print(f"Error con producto {pid}")

    print("\n" + "=" * 80)
    print("✓ Test completado exitosamente")
    print("=" * 80)

except Exception as e:
    print(f"\n✗ Error: {str(e)}")
    import traceback

    traceback.print_exc()
