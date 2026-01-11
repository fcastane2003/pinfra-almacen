#!/usr/bin/env python
"""
Script de verificación del flujo de facturas
Comprueba que todos los endpoints están funcionando correctamente
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:5000"


def test_login():
    """Verificar login"""
    print("[1] Verificando autenticación...")
    r = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"username": "admin", "password": "admin123"},
        timeout=5,
    )

    if r.status_code == 200:
        token = r.json()["access_token"]
        print("  ✓ Login exitoso")
        return token
    else:
        print(f"  ✗ Error de login: {r.status_code}")
        return None


def test_facturas(token):
    """Obtener facturas disponibles"""
    print("\n[2] Verificando endpoint de facturas...")
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(
        f"{BASE_URL}/api/compras/facturas?per_page=5", headers=headers, timeout=5
    )

    if r.status_code == 200:
        data = r.json()
        print(f"  ✓ API responde correctamente")
        print(f"  ✓ Facturas encontradas: {len(data.get('data', []))}")
        return data.get("data", [])
    else:
        print(f"  ✗ Error: {r.status_code}")
        return []


def test_endpoints(token, facturas):
    """Probar que los endpoints existen"""
    print("\n[3] Verificando endpoints de recepción...")

    if not facturas:
        print("  ⚠ No hay facturas para probar")
        return

    factura_id = facturas[0]["id"]
    headers = {"Authorization": f"Bearer {token}"}

    # Test 1: Validar recepción
    r = requests.get(
        f"{BASE_URL}/api/compras/facturas/{factura_id}/validar-recepcion",
        headers=headers,
        timeout=5,
    )
    if r.status_code in [200, 400, 422]:
        print(f"  ✓ GET /validar-recepcion: {r.status_code}")
    else:
        print(f"  ✗ GET /validar-recepcion: {r.status_code}")


def main():
    """Ejecutar todas las pruebas"""
    print("=" * 60)
    print("VERIFICACIÓN DEL FLUJO DE FACTURAS")
    print("=" * 60)

    token = test_login()
    if not token:
        print("\n✗ No se puede continuar sin autenticación")
        return

    facturas = test_facturas(token)
    if facturas:
        test_endpoints(token, facturas)

    print("\n" + "=" * 60)
    print("✓ VERIFICACIÓN COMPLETADA")
    print("=" * 60)
    print("\nPróximos pasos:")
    print("1. Abra http://127.0.0.1:5000 en su navegador")
    print("2. Inicie sesión con: admin / admin123")
    print("3. Vaya a Compras → Facturas")
    print("4. Haga clic en 'VER DETALLES' en una factura Borrador")
    print("5. Deberá ver la sección 'Recepción de Productos'")


if __name__ == "__main__":
    main()
