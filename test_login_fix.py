#!/usr/bin/env python
"""Test del login después de corregir base de datos"""

import requests
import time


def test_login():
    time.sleep(2)
    try:
        response = requests.post(
            "http://localhost:5000/api/auth/login",
            json={"username": "admin", "password": "admin"},
            timeout=5,
        )
        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            print("[OK] Login exitoso!")
            data = response.json()
            token = data.get("access_token", "N/A")
            print(f"Token recibido: {token[:50]}...")
            print(f'Usuario: {data.get("usuario", {}).get("nombre")}')
        else:
            print(f"[ERROR] Login fallido")
            print(f"Response: {response.text[:500]}")

    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {e}")


if __name__ == "__main__":
    test_login()
