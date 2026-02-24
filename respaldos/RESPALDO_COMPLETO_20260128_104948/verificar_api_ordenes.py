#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json

# Simular request al endpoint
url = "http://localhost:5000/api/compras/ordenes?page=1&per_page=100"

try:
    resp = requests.get(url, headers={"Authorization": "Bearer dummy"}, timeout=5)
    print("Status:", resp.status_code)
    if resp.ok:
        data = resp.json()
        if "data" in data:
            ordenes = data["data"]
            print(f"\nOrdenes devueltas: {len(ordenes)}")
            total = sum(float(o.get("total", 0)) for o in ordenes)
            total_iva = total * 1.16
            print(f"Total sin IVA: ${total:,.2f}")
            print(f"Total con IVA (x1.16): ${total_iva:,.2f}")
            print("\nPrimeras 3 ordenes:")
            for o in ordenes[:3]:
                print(
                    f"  {o.get('numero')}: total={o.get('total')}, total_con_iva={o.get('total_con_iva')}"
                )
except Exception as e:
    print("Error:", e)
