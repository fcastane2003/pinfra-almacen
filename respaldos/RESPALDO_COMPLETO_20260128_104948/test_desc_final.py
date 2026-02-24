#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test para verificar orden DESC sin auth (usando credenciales hardcodeadas)
"""
import requests
import json

BASE_URL = "http://localhost:5000"

# Primero obtener token
auth_data = {"username": "admin", "password": "password"}

print("🔐 Intentando obtener token...")
try:
    resp_auth = requests.post(f"{BASE_URL}/api/auth/login", json=auth_data, timeout=5)
    print(f"Status: {resp_auth.status_code}")

    if resp_auth.status_code == 200:
        token = resp_auth.json().get("access_token")
        print(f"✅ Token obtenido: {token[:20]}...")

        # Ahora llamar el endpoint con el token
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}

        print("\n📊 Llamando endpoint con token...")
        resp = requests.get(
            f"{BASE_URL}/api/requisiciones/requisiciones?page=1&per_page=5",
            headers=headers,
            timeout=5,
        )

        if resp.status_code == 200:
            data = resp.json()
            print(f"✅ Status: 200 OK")
            print(f"\n⭐ Primeros 5 IDs retornados:")
            for item in data.get("data", [])[:5]:
                print(f"   ID: {item.get('id')} | Número: {item.get('numero')}")

            # Verificar orden
            ids = [item.get("id") for item in data.get("data", [])]
            if ids == sorted(ids, reverse=True):
                print(f"\n✅✅✅ ¡ORDEN DESC CONFIRMADO! IDs: {ids}")
            else:
                print(f"\n❌ ORDEN INCORRECTO! Esperado DESC, obtenido: {ids}")
        else:
            print(f"❌ Error {resp.status_code}: {resp.text}")
    else:
        print(f"❌ Error auth {resp_auth.status_code}: {resp_auth.text}")

except Exception as e:
    print(f"❌ Error: {e}")
