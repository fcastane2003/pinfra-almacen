#!/usr/bin/env python3
"""Script para verificar qué está devolviendo el API actual del servidor."""

import subprocess
import time
import requests
import json

# Primero, obtener un token
print("Intentando obtener token del servidor...")

time.sleep(1)

try:
    # Intentar con primer usuario
    for username in ["francisco.castaneda", "cesar.carpio", "belem.garibay"]:
        try:
            resp = requests.post(
                "http://localhost:5000/api/auth/login",
                headers={"Content-Type": "application/json"},
                json={"username": username, "password": "password"},
                timeout=5,
            )

            data = resp.json()
            if "token" in data:
                token = data["token"]
                print(f"✓ Token obtenido con usuario: {username}")

                # Obtener órdenes del API HTTP real
                headers = {"Authorization": f"Bearer {token}"}
                resp2 = requests.get(
                    "http://localhost:5000/api/compras/ordenes?page=1&per_page=2",
                    headers=headers,
                    timeout=5,
                )

                if resp2.status_code == 200:
                    data2 = resp2.json()
                    if "data" in data2 and len(data2["data"]) > 0:
                        print("\n=== RESPUESTA DEL API HTTP ACTUAL ===")
                        orden = data2["data"][0]

                        print(f"\nPrimer orden:")
                        print(f"  total: {orden.get('total')}")
                        print(f"  total_con_iva: {orden.get('total_con_iva')}")
                        print(f"  subtotal: {orden.get('subtotal')}")
                        print(f"  iva: {orden.get('iva')}")

                        print("\n=== ANÁLISIS ===")
                        total = orden.get("total")
                        total_con_iva = orden.get("total_con_iva")

                        if total and total_con_iva:
                            # Esperar si total_con_iva = total * 1.16
                            if abs(total_con_iva - total * 1.16) < 0.01:
                                print(
                                    "✓ CORRECTO: El API devuelve total y total_con_iva separados"
                                )
                                print(
                                    f"  total_con_iva ({total_con_iva}) = total ({total}) * 1.16"
                                )
                            else:
                                print("✗ INCORRECTO: La relación no es la esperada")
                                print(f"  total: {total}")
                                print(f"  total_con_iva: {total_con_iva}")
                                print(f"  total * 1.16: {total * 1.16}")
                        break

        except Exception as e:
            continue

except Exception as e:
    print(f"Error: {e}")
    import traceback

    traceback.print_exc()
