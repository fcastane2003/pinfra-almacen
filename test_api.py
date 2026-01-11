#!/usr/bin/env python
import requests
import json

# Login
r = requests.post(
    "http://127.0.0.1:5000/api/auth/login",
    json={"username": "admin", "password": "admin123"},
    timeout=5,
)

if r.status_code == 200:
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Get a factura
    r2 = requests.get(
        "http://127.0.0.1:5000/api/compras/facturas?per_page=1&estado=Borrador",
        headers=headers,
        timeout=5,
    )

    if r2.status_code == 200:
        data = r2.json()
        if data.get("data"):
            factura = data["data"][0]
            print(f'[✓] Factura ID: {factura["id"]}')
            print(f'[✓] Estado: {factura["estado"]}')
            print(f'[✓] Número: {factura.get("numero_factura", "N/A")}')

            # Get details
            r3 = requests.get(
                f'http://127.0.0.1:5000/api/compras/facturas/{factura["id"]}',
                headers=headers,
                timeout=5,
            )
            if r3.status_code == 200:
                print(f"[✓] Detalles cargados correctamente")
                detail = r3.json()
                if detail.get("detalles"):
                    print(f'[✓] Cantidad de detalles: {len(detail["detalles"])}')
        else:
            print("[!] No hay facturas en estado Borrador")
    else:
        print(f"[✗] Error al obtener facturas: {r2.status_code}")
else:
    print(f"[✗] Error de login: {r.status_code}")
