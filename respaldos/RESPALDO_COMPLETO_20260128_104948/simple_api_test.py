#!/usr/bin/env python3
"""Prueba simple del API HTTP."""
import requests
import json

try:
    print("Conectando al API...")
    resp = requests.post(
        "http://localhost:5000/api/auth/login",
        json={"username": "francisco.castaneda", "password": "password"},
        timeout=10,
    )

    print(f"Status: {resp.status_code}")
    d = resp.json()

    if "token" in d:
        print("Token obtenido")
        token = d["token"]

        # Obtener órdenes
        headers = {"Authorization": f"Bearer {token}"}
        resp2 = requests.get(
            "http://localhost:5000/api/compras/ordenes?page=1&per_page=1",
            headers=headers,
            timeout=10,
        )

        if resp2.status_code == 200:
            data2 = resp2.json()
            if data2.get("data") and len(data2["data"]) > 0:
                orden = data2["data"][0]
                print(f"\nOrden del API:")
                print(f"  total: {orden.get('total')}")
                print(f"  total_con_iva: {orden.get('total_con_iva')}")
    else:
        print(f'Error: {d.get("error", "desconocido")}')

except Exception as e:
    print(f"Exception: {str(e)[:200]}")
