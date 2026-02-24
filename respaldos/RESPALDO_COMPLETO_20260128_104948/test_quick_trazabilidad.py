#!/usr/bin/env python3
import requests
import json

url = "http://localhost:5000/api/auth/login"
response = requests.post(url, json={"username": "admin", "password": "admin"})

print(f"Login Status: {response.status_code}")

if response.status_code == 200:
    data = response.json()
    token = data.get("access_token")

    print(f"Token obtenido: {token[:20]}...")

    # Ahora probar la ruta de trazabilidad
    headers = {"Authorization": f"Bearer {token}"}
    traz_url = "http://localhost:5000/api/inventario/productos/1/trazabilidad"
    traz_response = requests.get(traz_url, headers=headers)

    print(f"\nTrazabilidad Status: {traz_response.status_code}")

    if traz_response.status_code == 200:
        print("✓ RUTA FUNCIONA!")
        print(
            json.dumps(traz_response.json(), indent=2, ensure_ascii=False, default=str)
        )
    else:
        print(f"Error: {traz_response.text}")
else:
    print(f"Error login: {response.text}")
