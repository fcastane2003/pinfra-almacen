#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Testing del flujo Login 2FA con contraseña correcta
"""

from app import app
import pyotp
import json

USERNAME = "francisco.castaneda"
PASSWORD = "FCastaneda123"


def test_1_login():
    """TEST 1: Login basico"""
    print("\n[TEST 1] Login basico sin 2FA")
    with app.test_client() as client:
        resp = client.post(
            "/api/auth/login", json={"username": USERNAME, "password": PASSWORD}
        )
        print(f"  Status: {resp.status_code}")
        data = resp.get_json()
        if resp.status_code == 200:
            if "access_token" in data:
                print(f"  [OK] Token recibido")
                print(f"  [OK] 2FA requerido: {data.get('2fa_required', False)}")
                return True, data.get("access_token")
            else:
                print(f"  [INFO] {data}")
                return False, None
        else:
            print(f"  [FAIL] {data}")
            return False, None


def test_2_enable_2fa(token):
    """TEST 2: Habilitar 2FA"""
    print("\n[TEST 2] Habilitar 2FA")
    if not token:
        print("  [SKIP]")
        return False, None

    with app.test_client() as client:
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.post("/api/auth/2fa/enable", headers=headers)
        print(f"  Status: {resp.status_code}")
        data = resp.get_json()
        if resp.status_code == 200:
            secret = data.get("secret")
            print(
                f"  [OK] Secret: {secret[:20]}..." if secret else "  [FAIL] No secret"
            )
            print(f"  [OK] Recovery codes: {len(data.get('recovery_codes', []))}")
            return True, secret
        else:
            print(f"  [FAIL] {data}")
            return False, None


def test_3_verify_totp(token, secret):
    """TEST 3: Verificar TOTP"""
    print("\n[TEST 3] Verificar TOTP code")
    if not token or not secret:
        print("  [SKIP]")
        return False

    try:
        totp = pyotp.TOTP(secret)
        code = totp.now()
        print(f"  TOTP code: {code}")

        with app.test_client() as client:
            headers = {"Authorization": f"Bearer {token}"}
            resp = client.post(
                "/api/auth/2fa/verify",
                json={"secret": secret, "totp_code": code},
                headers=headers,
            )
            print(f"  Status: {resp.status_code}")
            data = resp.get_json()
            if resp.status_code == 200:
                print(f"  [OK] TOTP verificado")
                return True
            else:
                print(f"  [FAIL] {data}")
                return False
    except Exception as e:
        print(f"  [ERROR] {str(e)}")
        return False


def test_4_status(token):
    """TEST 4: Status 2FA"""
    print("\n[TEST 4] Status 2FA")
    if not token:
        print("  [SKIP]")
        return False

    with app.test_client() as client:
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.get("/api/auth/2fa/status", headers=headers)
        print(f"  Status: {resp.status_code}")
        data = resp.get_json()
        if resp.status_code == 200:
            print(f"  [OK] 2FA: {'Enabled' if data.get('enabled') else 'Disabled'}")
            return True
        else:
            print(f"  [FAIL] {data}")
            return False


def main():
    print("=" * 70)
    print("TESTING LOGIN 2FA - USANDO CONTRASEÑA CORRECTA")
    print("=" * 70)

    results = {}

    # Test 1
    success, token = test_1_login()
    results["Test 1: Login basico"] = "PASS" if success else "FAIL"

    # Test 2
    if token:
        success, secret = test_2_enable_2fa(token)
        results["Test 2: Enable 2FA"] = "PASS" if success else "FAIL"
    else:
        results["Test 2: Enable 2FA"] = "SKIP"
        secret = None

    # Test 3
    if token and secret:
        success = test_3_verify_totp(token, secret)
        results["Test 3: Verify TOTP"] = "PASS" if success else "FAIL"
    else:
        results["Test 3: Verify TOTP"] = "SKIP"

    # Test 4
    if token:
        success = test_4_status(token)
        results["Test 4: Status"] = "PASS" if success else "FAIL"
    else:
        results["Test 4: Status"] = "SKIP"

    # Resumen
    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    for name, result in results.items():
        status = "[OK]" if result == "PASS" else "[XX]" if result == "FAIL" else "[--]"
        print(f"{status} {name}: {result}")

    passed = sum(1 for v in results.values() if v == "PASS")
    total = len(results)
    print(f"\nResult: {passed}/{total} passed\n")


if __name__ == "__main__":
    main()
