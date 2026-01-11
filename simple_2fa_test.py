#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script simple para testing del flujo 2FA sin dependencias de colorización
"""

import requests
import json
import time
import sys

BASE_URL = "http://127.0.0.1:5000/api"


def test_login():
    """Prueba 1: Login basico"""
    print("\n=== TEST 1: Login basico ===")
    try:
        payload = {"usuario": "francisco.castaneda", "contrasena": "francisco123456"}
        r = requests.post(f"{BASE_URL}/auth/login", json=payload, timeout=5)
        print(f"Status: {r.status_code}")
        data = r.json()
        print(f"Token recibido: {bool(data.get('token'))}")
        if "error" in data:
            print(f"Error: {data['error']}")
        return r.status_code == 200
    except Exception as e:
        print(f"EXCEPTION: {str(e)[:100]}")
        return False


def test_2fa_enable():
    """Prueba 2: Habilitar 2FA"""
    print("\n=== TEST 2: Habilitar 2FA ===")
    try:
        # Login first
        payload = {"usuario": "francisco.castaneda", "contrasena": "francisco123456"}
        r = requests.post(f"{BASE_URL}/auth/login", json=payload, timeout=5)
        if r.status_code != 200:
            print("No se pudo hacer login")
            return False

        token = r.json().get("token")
        headers = {"Authorization": f"Bearer {token}"}

        # Enable 2FA
        r = requests.post(f"{BASE_URL}/auth/2fa/enable", headers=headers, timeout=5)
        print(f"Status: {r.status_code}")
        data = r.json()
        print(f"QR code recibido: {bool(data.get('qr_code'))}")
        print(f"Secret recibido: {bool(data.get('secret'))}")
        print(f"Recovery codes: {len(data.get('recovery_codes', []))}")
        return r.status_code == 200
    except Exception as e:
        print(f"EXCEPTION: {str(e)[:100]}")
        return False


def test_2fa_status():
    """Prueba 3: Verificar estado 2FA"""
    print("\n=== TEST 3: Estado 2FA ===")
    try:
        payload = {"usuario": "francisco.castaneda", "contrasena": "francisco123456"}
        r = requests.post(f"{BASE_URL}/auth/login", json=payload, timeout=5)
        if r.status_code != 200:
            print("No se pudo hacer login")
            return False

        token = r.json().get("token")
        headers = {"Authorization": f"Bearer {token}"}

        r = requests.get(f"{BASE_URL}/auth/2fa/status", headers=headers, timeout=5)
        print(f"Status: {r.status_code}")
        data = r.json()
        print(f"2FA enabled: {data.get('enabled')}")
        return r.status_code == 200
    except Exception as e:
        print(f"EXCEPTION: {str(e)[:100]}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("TESTING LOGIN 2FA")
    print("=" * 60)

    results = []
    results.append(("Login", test_login()))
    time.sleep(0.5)
    results.append(("Enable 2FA", test_2fa_enable()))
    time.sleep(0.5)
    results.append(("Status 2FA", test_2fa_status()))

    print("\n" + "=" * 60)
    print("RESUMEN")
    print("=" * 60)
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        print(f"{name}: {status}")

    total_passed = sum(1 for _, p in results if p)
    print(f"\nTotal: {total_passed}/{len(results)} passed")
    sys.exit(0 if total_passed == len(results) else 1)
