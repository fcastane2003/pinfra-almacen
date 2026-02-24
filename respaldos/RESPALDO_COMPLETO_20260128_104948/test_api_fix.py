import requests
import json

try:
    # Login
    r = requests.post(
        "http://localhost:5000/api/auth/login",
        json={"username": "admin", "password": "admin"},
        timeout=5,
    )
    if r.status_code == 200:
        token = r.json()["access_token"]

        # Test endpoint /api/compras/ordenes
        print("=== Endpoint /api/compras/ordenes ===")
        r2 = requests.get(
            "http://localhost:5000/api/compras/ordenes?page=1&per_page=2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r2.status_code == 200:
            data = r2.json()
            print(f"Status: {r2.status_code}")
            print(f'Total órdenes en DB: {data.get("total")}')
            if data.get("data"):
                orden = data["data"][0]
                print(f"\nPrimer orden:")
                print(f'  - subtotal: {orden.get("subtotal")}')
                print(f'  - iva: {orden.get("iva")}')
                print(f'  - total: {orden.get("total")}')
                print(f'  - total_con_iva: {orden.get("total_con_iva")}')
                if orden.get("subtotal"):
                    print(
                        f'\nCálculo correcto: {orden.get("subtotal")} * 1.16 = {orden.get("subtotal") * 1.16}'
                    )
        else:
            print(f"Error: {r2.status_code}")
    else:
        print(f"Login error: {r.status_code}")
        print(r.text)
except Exception as e:
    print(f"Error: {e}")
