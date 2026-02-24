import requests
import json

# Login
r = requests.post(
    "http://localhost:5000/api/auth/login",
    json={"username": "admin", "password": "admin"},
)
data = r.json()
token = data.get("access_token")

if token:
    print("✓ Login exitoso\n")

    # Test de la API de ordenes
    r2 = requests.get(
        "http://localhost:5000/api/compras/ordenes?page=1&per_page=1",
        headers={"Authorization": f"Bearer {token}"},
    )
    data = r2.json()

    if "data" in data and len(data["data"]) > 0:
        orden = data["data"][0]
        print("PRIMER ORDEN:")
        print(f'  total: {orden.get("total")}')
        print(f'  total_con_iva: {orden.get("total_con_iva")}')
        print(f'  subtotal: {orden.get("subtotal")}')
        print(f'  iva: {orden.get("iva")}')
        print(f"\nRESPUESTA COMPLETA:")
        print(json.dumps(orden, indent=2))
    else:
        print("No hay datos")
else:
    print("Login fallido")
