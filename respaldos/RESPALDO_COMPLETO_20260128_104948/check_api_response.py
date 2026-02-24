#!/usr/bin/env python3
"""Script para verificar qué devuelve realmente el API."""

import requests
import json
import time
import sys

time.sleep(2)

try:
    # Login con credenciales al endpoint de login real
    resp = requests.post(
        "http://localhost:5000/api/auth/login",
        headers={"Content-Type": "application/json"},
        json={"username": "admin", "password": "admin"},
        timeout=5,
    )
    print(f"Test-Login Status: {resp.status_code}")
    data = resp.json()

    if "token" in data:
        token = data["token"]
        print(f"✓ Token obtenido\n")

        # Órdenes
        headers = {"Authorization": f"Bearer {token}"}
        resp2 = requests.get(
            "http://localhost:5000/api/compras/ordenes?page=1&per_page=3",
            headers=headers,
            timeout=5,
        )
        print(f"Órdenes Status: {resp2.status_code}")
        ordenes_data = resp2.json()

        if "data" in ordenes_data and len(ordenes_data["data"]) > 0:
            orden = ordenes_data["data"][0]
            print(f"\n=== RESPUESTA DEL API ===")
            print(f"Primer orden:")
            print(f'  total: {orden.get("total")}')
            print(f'  total_con_iva: {orden.get("total_con_iva")}')
            print(f'  iva: {orden.get("iva")}')

            print(f"\n=== ANÁLISIS ===")
            total = orden.get("total")
            total_con_iva = orden.get("total_con_iva")

            if total and total_con_iva:
                if total_con_iva == total * 1.16:
                    print(f"✓ CORRECTO: total_con_iva = total * 1.16")
                    print(f"  {total_con_iva} = {total} * 1.16")
                else:
                    print(f"✗ INCORRECTO: Las relaciones no son correctas")
                    print(f"  total_con_iva = {total_con_iva}")
                    print(f"  total * 1.16 = {total * 1.16}")
        else:
            print(f"No hay órdenes en la respuesta")
    else:
        print(f"No se obtuvo token")
        print(f"Respuesta: {json.dumps(data, indent=2)}")

except Exception as e:
    print(f"Error: {e}")
    import traceback

    traceback.print_exc()
