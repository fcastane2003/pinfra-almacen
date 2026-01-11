#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
OPCION 2: Testing End-to-End (E2E) Manual 2FA Flow

Verifica el flujo completo de 2FA:
1. Login sin 2FA -> JWT completo
2. Enable 2FA -> QR + recovery codes
3. Verify TOTP -> 2FA activo
4. Logout
5. Login con 2FA -> Requiere codigo
6. Verify TOTP en login -> JWT completo
"""

from app import app
import pyotp
import json

USERNAME = "francisco.castaneda"
PASSWORD = "FCastaneda123"


def print_header(text):
    print(f"\n{'='*70}")
    print(f"{text:^70}")
    print(f"{'='*70}\n")


def print_section(text):
    print(f"\n[{text}]")
    print("-" * 70)


def test_1_login_without_2fa():
    """Paso 1: Login sin 2FA habilitado"""
    print_section("PASO 1: Login sin 2FA")

    with app.test_client() as client:
        resp = client.post(
            "/api/auth/login", json={"username": USERNAME, "password": PASSWORD}
        )
        data = resp.get_json()

        if resp.status_code == 200:
            print(f"[OK] Login exitoso")
            print(f"   - Status: {resp.status_code}")
            print(f"   - Access Token: {data.get('access_token', 'N/A')[:50]}...")
            print(f"   - 2FA Required: {data.get('2fa_required', False)}")
            return True, data.get("access_token")
        else:
            print(f"[XX] Login fallo")
            print(f"   - Status: {resp.status_code}")
            print(f"   - Error: {data}")
            return False, None


def test_2_enable_2fa(token):
    """Paso 2: Habilitar 2FA"""
    print_section("PASO 2: Habilitar 2FA")

    if not token:
        print("[--] Skipped (no token)")
        return False, None, None

    with app.test_client() as client:
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.post("/api/auth/2fa/enable", headers=headers)
        data = resp.get_json()

        if resp.status_code == 200:
            secret = data.get("secret")
            recovery_codes = data.get("recovery_codes", [])
            print(f"[OK] 2FA habilitado")
            print(f"   - Status: {resp.status_code}")
            print(f"   - Secret: {secret[:20]}..." if secret else "   - Secret: N/A")
            print(f"   - Recovery Codes: {len(recovery_codes)} generados")
            if recovery_codes:
                print(f"   - Ejemplo: {recovery_codes[0]}")
            return True, secret, recovery_codes
        else:
            print(f"[XX] Enable 2FA fallo")
            print(f"   - Status: {resp.status_code}")
            print(f"   - Error: {data}")
            return False, None, None


def test_3_verify_totp(token, secret):
    """Paso 3: Verificar TOTP para habilitar 2FA"""
    print_section("PASO 3: Verificar TOTP")

    if not token or not secret:
        print("[--] Skipped (no token or secret)")
        return False

    try:
        totp = pyotp.TOTP(secret)
        code = totp.now()

        print(f"   Codigo TOTP generado: {code}")

        with app.test_client() as client:
            headers = {"Authorization": f"Bearer {token}"}
            resp = client.post(
                "/api/auth/2fa/verify",
                json={"secret": secret, "totp_code": code},
                headers=headers,
            )
            data = resp.get_json()

            if resp.status_code == 200:
                print(f"[OK] TOTP verificado exitosamente")
                print(f"   - Status: {resp.status_code}")
                print(f"   - 2FA ahora esta HABILITADO")
                return True
            else:
                print(f"[XX] TOTP verification fallo")
                print(f"   - Status: {resp.status_code}")
                print(f"   - Error: {data}")
                return False
    except Exception as e:
        print(f"[XX] Error: {str(e)}")
        return False


def test_4_login_with_2fa():
    """Paso 4: Login nuevamente (2FA ahora requerido)"""
    print_section("PASO 4: Login con 2FA activo")

    with app.test_client() as client:
        resp = client.post(
            "/api/auth/login", json={"username": USERNAME, "password": PASSWORD}
        )
        data = resp.get_json()

        if resp.status_code == 200:
            two_fa_required = data.get("2fa_required", False)
            if two_fa_required:
                print(f"[OK] Login requiere 2FA")
                print(f"   - Status: {resp.status_code}")
                print(f"   - 2FA Required: {two_fa_required}")
                print(f"   - Temp Token: {data.get('temp_token', 'N/A')[:50]}...")
                return True, data.get("temp_token")
            else:
                print(f"[**] 2FA NO requerido (deberia estarlo)")
                print(f"   - Status: {resp.status_code}")
                return False, None
        else:
            print(f"[XX] Login fallo")
            print(f"   - Status: {resp.status_code}")
            print(f"   - Error: {data}")
            return False, None


def test_5_verify_totp_login(secret, temp_token):
    """Paso 5: Verificar TOTP durante login"""
    print_section("PASO 5: Verificar TOTP en Login")

    if not secret or not temp_token:
        print("[--] Skipped (no secret or temp_token)")
        return False

    try:
        totp = pyotp.TOTP(secret)
        code = totp.now()

        print(f"   Codigo TOTP generado: {code}")

        with app.test_client() as client:
            resp = client.post(
                "/api/auth/2fa/verify-login",
                json={"code": code},
                headers={"Authorization": f"Bearer {temp_token}"},
            )
            data = resp.get_json()

            if resp.status_code == 200:
                print(f"[OK] Login 2FA completado exitosamente")
                print(f"   - Status: {resp.status_code}")
                print(
                    f"   - Access Token recibido: {data.get('access_token', 'N/A')[:50]}..."
                )
                return True
            else:
                print(f"[XX] Verify TOTP login fallo")
                print(f"   - Status: {resp.status_code}")
                print(f"   - Error: {data}")
                return False
    except Exception as e:
        print(f"[XX] Error: {str(e)}")
        return False


def test_6_invalid_totp(secret, temp_token):
    """Paso 6: Intentar con codigo TOTP invalido"""
    print_section("PASO 6: Codigo TOTP Invalido (Negative Test)")

    if not secret or not temp_token:
        print("[--] Skipped (no secret or temp_token)")
        return False

    print(f"   Enviando codigo invalido: 000000")

    with app.test_client() as client:
        resp = client.post(
            "/api/auth/2fa/verify-login",
            json={"code": "000000"},
            headers={"Authorization": f"Bearer {temp_token}"},
        )
        data = resp.get_json()

        if resp.status_code != 200:
            print(f"[OK] Sistema rechazo codigo invalido (esperado)")
            print(f"   - Status: {resp.status_code}")
            print(f"   - Error: {data.get('error', 'N/A')}")
            return True
        else:
            print(f"[XX] Sistema acepto codigo invalido (PROBLEMA)")
            print(f"   - Status: {resp.status_code}")
            return False


def main():
    print_header("OPCION 2: TESTING E2E MANUAL 2FA FLOW")

    results = {}
    token = None
    secret = None
    recovery_codes = None
    temp_token = None

    # Paso 1: Login sin 2FA
    success, token = test_1_login_without_2fa()
    results["Paso 1: Login sin 2FA"] = "[OK] PASS" if success else "[XX] FAIL"

    # Paso 2: Habilitar 2FA
    if token:
        success, secret, recovery_codes = test_2_enable_2fa(token)
        results["Paso 2: Enable 2FA"] = "[OK] PASS" if success else "[XX] FAIL"
    else:
        results["Paso 2: Enable 2FA"] = "[--] SKIP"

    # Paso 3: Verificar TOTP
    if token and secret:
        success = test_3_verify_totp(token, secret)
        results["Paso 3: Verify TOTP"] = "[OK] PASS" if success else "[XX] FAIL"
    else:
        results["Paso 3: Verify TOTP"] = "[--] SKIP"

    # Paso 4: Login con 2FA
    success, temp_token = test_4_login_with_2fa()
    results["Paso 4: Login con 2FA"] = "[OK] PASS" if success else "[XX] FAIL"

    # Paso 5: Verificar TOTP en login
    if secret and temp_token:
        success = test_5_verify_totp_login(secret, temp_token)
        results["Paso 5: Verify TOTP Login"] = "[OK] PASS" if success else "[XX] FAIL"
    else:
        results["Paso 5: Verify TOTP Login"] = "[--] SKIP"

    # Paso 6: Invalid TOTP
    if secret and temp_token:
        success = test_6_invalid_totp(secret, temp_token)
        results["Paso 6: Invalid TOTP (Neg Test)"] = (
            "[OK] PASS" if success else "[XX] FAIL"
        )
    else:
        results["Paso 6: Invalid TOTP (Neg Test)"] = "[--] SKIP"

    # Resumen
    print_header("RESUMEN")
    for name, result in results.items():
        print(f"{result} {name}")

    passed = sum(1 for v in results.values() if "PASS" in v)
    total = len([v for v in results.values() if "SKIP" not in v])
    print(f"\nResultado: {passed}/{total} tests passed")

    if passed == total:
        print("\n[OK] OPCION 2: COMPLETADA EXITOSAMENTE\n")
    else:
        print(f"\n[**] {total - passed} tests requieren revision\n")


if __name__ == "__main__":
    main()
