#!/usr/bin/env python3
"""
TEST: Automatización de Workflows - Crear OC desde Requisición
Prueba el nuevo endpoint de automatización
"""

import requests
import json
from datetime import datetime

# Configuración
BASE_URL = "http://localhost:5000"
USERNAME = "admin"
PASSWORD = "admin123"


def test_automatizacion():
    """Ejecutar pruebas de automatización"""

    print("\n" + "=" * 70)
    print("TEST: AUTOMATIZACIÓN - CREAR OC DESDE REQUISICIÓN")
    print("=" * 70 + "\n")

    # 1. Login
    print("[1/4] Obteniendo token JWT...")
    login_data = {"username": USERNAME, "password": PASSWORD}
    r = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)

    if r.status_code != 200:
        print(f"❌ Error en login: {r.status_code} - {r.text}")
        return

    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"✓ Token obtenido\n")

    # 2. Obtener requisiciones pendientes de OC
    print("[2/4] Obteniendo requisiciones aprobadas sin OC...")
    r = requests.get(
        f"{BASE_URL}/api/compras/automatizacion/requisiciones-pendientes-oc",
        headers=headers,
    )

    if r.status_code != 200:
        print(f"❌ Error: {r.status_code} - {r.text}")
        return

    data = r.json()
    cantidad = data.get("cantidad", 0)
    requisiciones = data.get("requisiciones", [])

    print(f"✓ Requisiciones encontradas: {cantidad}")

    if cantidad == 0:
        print("  ℹ  No hay requisiciones aprobadas sin OC\n")
        return

    # Mostrar primeras 5
    for i, req in enumerate(requisiciones[:5], 1):
        print(
            f"  {i}. REQ-{req['numero']} | Solicitante: {req['solicitante']} | Detalles: {req['cantidad_detalles']}"
        )

    print()

    # 3. Crear OC automática desde la primera requisición disponible
    if requisiciones:
        print("[3/4] Creando OC automática...")

        requisicion_id = requisiciones[0]["requisicion_id"]
        payload = {
            "requisicion_id": requisicion_id,
            # "proveedor_id": 1  # Opcional
        }

        r = requests.post(
            f"{BASE_URL}/api/compras/automatizacion/crear-oc-desde-requisicion",
            json=payload,
            headers=headers,
        )

        if r.status_code == 201:
            resultado = r.json()
            print(f"✓ OC CREADA EXITOSAMENTE")
            print(f"  - Número: {resultado.get('numero_oc')}")
            print(f"  - ID: {resultado.get('orden_id')}")
            print(f"  - Total: ${resultado.get('total'):.2f}")
            print(f"  - Mensaje: {resultado.get('mensaje')}\n")

        else:
            print(f"❌ Error: {r.status_code}")
            print(f"  {r.json()}\n")

    # 4. Verificar: Listar OC creadas
    print("[4/4] Verificando OCs creadas (últimas 5)...")
    r = requests.get(
        f"{BASE_URL}/api/compras/ordenes?page=1&per_page=5", headers=headers
    )

    if r.status_code == 200:
        ordenes = r.json().get("ordenes", [])
        print(f"✓ Total de OCs en sistema: {len(ordenes)}")

        for oc in ordenes[:3]:
            print(
                f"  - {oc['numero']} | Proveedor: {oc.get('proveedor', 'N/A')} | Total: ${oc.get('total', 0):.2f}"
            )

    print("\n" + "=" * 70)
    print("✅ PRUEBA COMPLETADA")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    try:
        test_automatizacion()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: No se puede conectar a http://localhost:5000")
        print("   ¿Flask está corriendo? Ejecuta: python app.py\n")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}\n")
