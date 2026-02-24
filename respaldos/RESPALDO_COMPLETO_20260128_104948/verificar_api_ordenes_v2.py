#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json

# Login
login_url = "http://localhost:5000/api/auth/login"
login_data = {"username": "admin", "password": "admin"}

try:
    resp = requests.post(login_url, json=login_data, timeout=5)
    print("Login status:", resp.status_code)

    if resp.ok:
        login_resp = resp.json()
        if "access_token" in login_resp:
            token = login_resp["access_token"]
            print("Token obtenido")

            # Ahora obtener órdenes
            url = "http://localhost:5000/api/compras/ordenes?page=1&per_page=100"
            headers = {"Authorization": f"Bearer {token}"}

            resp2 = requests.get(url, headers=headers, timeout=5)
            print("Órdenes status:", resp2.status_code)

            if resp2.ok:
                data = resp2.json()
                if "data" in data:
                    ordenes = data["data"]
                    print(f"\nOrdenes devueltas: {len(ordenes)}")
                    total = sum(float(o.get("total", 0)) for o in ordenes)
                    total_iva = total * 1.16
                    print(f"Total sin IVA: ${total:,.2f}")
                    print(f"Total con IVA (x1.16): ${total_iva:,.2f}")
                    print("\nPrimeras 3 ordenes:")
                    for o in ordenes[:3]:
                        numero = o.get("numero")
                        total_val = o.get("total")
                        total_con_iva_val = o.get("total_con_iva")
                        print(
                            f"  {numero}: total={total_val}, total_con_iva={total_con_iva_val}"
                        )
        else:
            print("No token en respuesta:", login_resp)
    else:
        print("Login error:", resp.text)
except Exception as e:
    print("Error:", e)
