import requests
import json
import time

time.sleep(5)

try:
    r = requests.post(
        "http://localhost:5000/api/auth/login",
        json={"username": "admin", "password": "admin"},
        timeout=5,
    )
    print(f"Login status: {r.status_code}")

    if r.status_code == 200:
        token = r.json().get("access_token")
        r2 = requests.get(
            "http://localhost:5000/api/compras/ordenes?page=1&per_page=1",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        data = r2.json()
        if "data" in data and len(data["data"]) > 0:
            orden = data["data"][0]
            print(f"\nPRIMER ORDEN:")
            print(f"  total: {orden.get('total')}")
            print(f"  total_con_iva: {orden.get('total_con_iva')}")
            print(f"  subtotal: {orden.get('subtotal')}")
            print(f"\nMATEMATICA:")
            total = orden.get("total")
            iva = orden.get("iva")
            print(f"  {total} * 1.16 = {float(total) * 1.16 if total else 'N/A'}")
except Exception as e:
    print(f"Error: {e}")
