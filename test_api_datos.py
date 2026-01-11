#!/usr/bin/env python3
import requests
import json

login_data = {"username": "admin", "password": "admin123"}
r = requests.post("http://127.0.0.1:5000/api/auth/login", json=login_data)

if r.status_code == 200:
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Test inventario/productos
    r2 = requests.get(
        "http://127.0.0.1:5000/api/inventario/productos?page=1&per_page=5",
        headers=headers,
    )
    data = r2.json()

    print("=" * 80)
    print("TEST DIRECTO DE API - PRODUCTOS")
    print("=" * 80)
    print(f"Status: {r2.status_code}")
    print(f'Productos en respuesta: {len(data.get("items", []))}')

    if data.get("items"):
        print("\nPrimeros 3 productos:")
        for prod in data["items"][:3]:
            print(
                f'  - {prod["nombre"]} (SKU: {prod["sku"]}) Stock: {prod["stock_actual"]}'
            )
    else:
        print("NO HAY ITEMS EN LA RESPUESTA")
        print(json.dumps(data, indent=2)[:500])
else:
    print(f"Error login: {r.status_code}")
