#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test HTTP para verificar qué está retornando el endpoint API
"""
import requests
import json

API_URL = "http://localhost:5000/api/requisiciones/requisiciones"

# Sin autenticación (para ver qué pasa)
try:
    print("🔍 Llamando endpoint sin token...")
    response = requests.get(API_URL, timeout=5)
    print(f"Status Code: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ Respuesta recibida:")
        print(f"Total items: {data.get('total', 'N/A')}")
        print(f"\nPrimeros 5 IDs en respuesta:")
        for item in data.get("data", [])[:5]:
            print(f"  ID: {item.get('id')} | Número: {item.get('numero')}")
    else:
        print(f"❌ Error HTTP {response.status_code}: {response.text}")

except Exception as e:
    print(f"❌ Error: {e}")
