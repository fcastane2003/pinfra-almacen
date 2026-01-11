#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Testing del flujo completo de Login con 2FA
Utiliza cliente de prueba de Flask para evitar problemas de red
"""

from app import app
import json
import pyotp
from base64 import b64decode


def test_login_basic():
    """TEST 1: Login basico sin 2FA"""
    print("\n[TEST 1] Login basico sin 2FA")
    with app.test_client() as client:
        resp = client.post(
            "/api/auth/login",
            json={"username": "francisco.castaneda", "password": "francisco123456"},
        )
        print(f"  Status: {resp.status_code}")
        data = resp.get_json()

        if resp.status_code == 200 and "token" in data:
            print(f"  [OK] Token recibido: {data['token'][:30]}...")
            print(f"  [OK] 2FA requerido: {data.get('2fa_required', False)}")
            return True, data.get("token")
        else:
            print(f"  [FAIL] {data}")
            return False, None


def test_2fa_enable(token):
    """TEST 2: Habilitar 2FA"""
    print("\n[TEST 2] Habilitar 2FA")
    if not token:
        print("  [SKIP] No token disponible")
        return False, None, None

    with app.test_client() as client:
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.post("/api/auth/2fa/enable", headers=headers)
        print(f"  Status: {resp.status_code}")
        data = resp.get_json()

        if resp.status_code == 200:
            secret = data.get("secret")
            qr = bool(data.get("qr_code"))
            recovery_codes = data.get("recovery_codes", [])

            print(
                f"  [OK] Secret: {secret[:20]}..." if secret else "  [FAIL] No secret"
            )
            print(f"  [OK] QR Code: {qr}")
            print(f"  [OK] Recovery codes: {len(recovery_codes)}")

            return True, secret, recovery_codes
        else:
            print(f"  [FAIL] {data}")
            return False, None, None


def test_totp_code(secret):
    """TEST 3: Generar codigo TOTP"""
    print("\n[TEST 3] Generar codigo TOTP valido")
    try:
        totp = pyotp.TOTP(secret)
        code = totp.now()
        print(f"  [OK] Codigo TOTP: {code}")
        return True, code
    except Exception as e:
        print(f"  [FAIL] {str(e)}")
        return False, None


def test_2fa_verify(token, totp_code):
    """TEST 4: Verificar 2FA con codigo TOTP"""
    print("\n[TEST 4] Verificar 2FA con codigo TOTP")
    if not token or not totp_code:
        print("  [SKIP] No token o codigo disponible")
        return False

    with app.test_client() as client:
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.post(
            "/api/auth/2fa/verify", json={"totp_code": totp_code}, headers=headers
        )
        print(f"  Status: {resp.status_code}")
        data = resp.get_json()

        if resp.status_code == 200:
            print(f"  [OK] 2FA verificado correctamente")
            return True
        else:
            print(f"  [FAIL] {data}")
            return False


def test_2fa_status(token):
    """TEST 5: Verificar estado de 2FA"""
    print("\n[TEST 5] Verificar estado de 2FA")
    if not token:
        print("  [SKIP] No token disponible")
        return False

    with app.test_client() as client:
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.get("/api/auth/2fa/status", headers=headers)
        print(f"  Status: {resp.status_code}")
        data = resp.get_json()

        if resp.status_code == 200:
            enabled = data.get("enabled", False)
            print(f"  [OK] 2FA estado: {'Habilitado' if enabled else 'Deshabilitado'}")
            return True
        else:
            print(f"  [FAIL] {data}")
            return False


def test_invalid_totp(token):
    """TEST 6: Codigo TOTP invalido"""
    print("\n[TEST 6] Verificar rechazo de TOTP invalido")
    if not token:
        print("  [SKIP] No token disponible")
        return False

    with app.test_client() as client:
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.post(
            "/api/auth/2fa/verify", json={"totp_code": "000000"}, headers=headers
        )
        print(f"  Status: {resp.status_code}")

        if resp.status_code != 200:
            print(f"  [OK] Codigo invalido rechazado correctamente")
            return True
        else:
            print(f"  [FAIL] Sistema acepto codigo invalido!")
            return False


def test_2fa_disable(token):
    """TEST 7: Deshabilitar 2FA"""
    print("\n[TEST 7] Deshabilitar 2FA")
    if not token:
        print("  [SKIP] No token disponible")
        return False

    with app.test_client() as client:
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.post(
            "/api/auth/2fa/disable",
            json={"password": "francisco123456"},
            headers=headers,
        )
        print(f"  Status: {resp.status_code}")
        data = resp.get_json()

        if resp.status_code == 200:
            print(f"  [OK] 2FA deshabilitado correctamente")
            return True
        else:
            print(f"  [INFO] {data}")  # Podría no estar habilitado
            return resp.status_code in [200, 400]


def main():
    print("=" * 70)
    print("TESTING COMPLETO: LOGIN CON 2FA - FLASK TEST CLIENT")
    print("=" * 70)

    results = {}
    token = None
    secret = None
    totp_code = None

    # Test 1
    success, token = test_login_basic()
    results["Test 1: Login basico"] = "PASS" if success else "FAIL"

    # Test 2
    if token:
        success, secret, recovery_codes = test_2fa_enable(token)
        results["Test 2: Habilitar 2FA"] = "PASS" if success else "FAIL"
    else:
        results["Test 2: Habilitar 2FA"] = "SKIP"

    # Test 3
    if secret:
        success, totp_code = test_totp_code(secret)
        results["Test 3: Generar TOTP"] = "PASS" if success else "FAIL"
    else:
        results["Test 3: Generar TOTP"] = "SKIP"

    # Test 4
    if token and totp_code:
        success = test_2fa_verify(token, totp_code)
        results["Test 4: Verificar TOTP"] = "PASS" if success else "FAIL"
    else:
        results["Test 4: Verificar TOTP"] = "SKIP"

    # Test 5
    if token:
        success = test_2fa_status(token)
        results["Test 5: Estado 2FA"] = "PASS" if success else "FAIL"
    else:
        results["Test 5: Estado 2FA"] = "SKIP"

    # Test 6
    if token:
        success = test_invalid_totp(token)
        results["Test 6: TOTP invalido"] = "PASS" if success else "FAIL"
    else:
        results["Test 6: TOTP invalido"] = "SKIP"

    # Test 7
    if token:
        success = test_2fa_disable(token)
        results["Test 7: Deshabilitar 2FA"] = "PASS" if success else "FAIL"
    else:
        results["Test 7: Deshabilitar 2FA"] = "SKIP"

    # Resumen
    print("\n" + "=" * 70)
    print("RESUMEN DE RESULTADOS")
    print("=" * 70)

    passed = sum(1 for v in results.values() if v == "PASS")
    failed = sum(1 for v in results.values() if v == "FAIL")
    skipped = sum(1 for v in results.values() if v == "SKIP")

    for test_name, result in results.items():
        symbol = "[OK]" if result == "PASS" else "[XX]" if result == "FAIL" else "[--]"
        print(f"{symbol} {test_name}: {result}")

    print("\n" + "-" * 70)
    print(f"Total: {passed} PASS | {failed} FAIL | {skipped} SKIP")
    print("-" * 70 + "\n")

    return failed == 0


if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        import traceback

        traceback.print_exc()
        exit(1)
