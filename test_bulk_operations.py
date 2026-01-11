"""
Script de prueba para operaciones en lote (TAREA 4)
"""

import requests
import json
from datetime import datetime

# Configuración
API_BASE_URL = "http://127.0.0.1:5000/api"
LOGIN_ENDPOINT = f"{API_BASE_URL}/auth/login"

# Credenciales
LOGIN_DATA = {"username": "admin", "password": "admin123"}


def obtener_token():
    """Obtiene token JWT"""
    print("[SETUP] Obteniendo token JWT...")
    try:
        response = requests.post(LOGIN_ENDPOINT, json=LOGIN_DATA)
        if response.status_code == 200:
            token = response.json().get("access_token")
            print("✓ Token obtenido\n")
            return token
        else:
            print(f"✗ Error: {response.status_code}")
            return None
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return None


def test_bulk_requisiciones(token):
    """Prueba cambio de estado en lote para requisiciones"""
    print("[1/3] Prueba: Cambio de estado en lote - REQUISICIONES")
    print("-" * 60)

    headers = {"Authorization": f"Bearer {token}"}

    # Primero obtener requisiciones Pendientes
    print("  Consultando requisiciones disponibles...")
    url = f"{API_BASE_URL}/requisiciones/busqueda/requisiciones?estado=Pendiente&por_pagina=5"
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"  ✗ Error obteniendo requisiciones: {response.status_code}")
        return

    data = response.json()
    requisiciones = data.get("items", [])

    if not requisiciones:
        print("  ℹ  No hay requisiciones Pendientes disponibles")
        print("  → Saltando prueba de cambio de estado")
        return

    # Preparar IDs
    ids = [req["id"] for req in requisiciones[: min(3, len(requisiciones))]]
    print(f"  Encontradas {len(requisiciones)} requisiciones")
    print(f"  Seleccionadas {len(ids)} para cambio de estado")

    # Cambiar estado a "Aprobada"
    print(f"  Cambiando {len(ids)} requisiciones a 'Aprobada'...")
    url = f"{API_BASE_URL}/requisiciones/bulk/cambiar-estado"
    payload = {
        "ids": ids,
        "nuevo_estado": "Aprobada",
        "observaciones": "Aprobadas en lote por script de prueba",
    }

    response = requests.post(url, json=payload, headers=headers)

    if response.status_code in [200, 400]:
        resultado = response.json()
        if resultado.get("exito"):
            print(f"  ✓ ÉXITO: {resultado['mensaje']}")
            print(f"    Procesadas: {resultado['procesadas']}/{len(ids)}")
            if resultado["detalles"]:
                for detalle in resultado["detalles"][:3]:
                    if detalle.get("exito"):
                        print(
                            f"    • {detalle['numero']}: {detalle['estado_anterior']} → {detalle['estado_nuevo']}"
                        )
        else:
            print(f"  ✗ ERROR: {resultado['mensaje']}")
    else:
        print(f"  ✗ Error HTTP: {response.status_code}")

    print("  ✓ Prueba de requisiciones completada\n")


def test_bulk_ordenes(token):
    """Prueba cambio de estado en lote para órdenes"""
    print("[2/3] Prueba: Cambio de estado en lote - ÓRDENES DE COMPRA")
    print("-" * 60)

    headers = {"Authorization": f"Bearer {token}"}

    # Obtener órdenes Pendientes
    print("  Consultando órdenes disponibles...")
    url = f"{API_BASE_URL}/compras/busqueda/ordenes?estado=Pendiente&por_pagina=5"
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"  ✗ Error obteniendo órdenes: {response.status_code}")
        return

    data = response.json()
    ordenes = data.get("items", [])

    if not ordenes:
        print("  ℹ  No hay órdenes Pendientes disponibles")
        print("  → Saltando prueba de cambio de estado")
        return

    # Preparar IDs
    ids = [oc["id"] for oc in ordenes[: min(3, len(ordenes))]]
    print(f"  Encontradas {len(ordenes)} órdenes")
    print(f"  Seleccionadas {len(ids)} para cambio de estado")

    # Cambiar estado a "Aprobada"
    print(f"  Cambiando {len(ids)} órdenes a 'Aprobada'...")
    url = f"{API_BASE_URL}/compras/bulk/cambiar-estado"
    payload = {
        "ids": ids,
        "nuevo_estado": "Aprobada",
        "observaciones": "Aprobadas en lote por script de prueba",
    }

    response = requests.post(url, json=payload, headers=headers)

    if response.status_code in [200, 400]:
        resultado = response.json()
        if resultado.get("exito"):
            print(f"  ✓ ÉXITO: {resultado['mensaje']}")
            print(f"    Procesadas: {resultado['procesadas']}/{len(ids)}")
            if resultado["detalles"]:
                for detalle in resultado["detalles"][:3]:
                    if detalle.get("exito"):
                        print(
                            f"    • {detalle['numero']}: {detalle['estado_anterior']} → {detalle['estado_nuevo']}"
                        )
        else:
            print(f"  ✗ ERROR: {resultado['mensaje']}")
    else:
        print(f"  ✗ Error HTTP: {response.status_code}")

    print("  ✓ Prueba de órdenes completada\n")


def test_bulk_stock(token):
    """Prueba operaciones en lote de stock"""
    print("[3/3] Prueba: Operaciones en lote - MOVIMIENTOS DE STOCK")
    print("-" * 60)

    headers = {"Authorization": f"Bearer {token}"}

    # Preparar operaciones de stock
    print("  Preparando operaciones de stock...")
    operaciones = [
        {"producto_id": 1, "cantidad": 5, "tipo": "Entrada"},
        {"producto_id": 2, "cantidad": 2, "tipo": "Salida"},
        {"producto_id": 3, "cantidad": 1, "tipo": "Ajuste"},
    ]

    print(f"  Total de operaciones: {len(operaciones)}")
    for op in operaciones:
        print(
            f"    • Producto {op['producto_id']}: {op['tipo']} {op['cantidad']} unidades"
        )

    # Ejecutar operaciones
    print(f"  Ejecutando {len(operaciones)} operaciones...")
    url = f"{API_BASE_URL}/inventario/bulk/movimientos-stock"
    payload = {
        "operaciones": operaciones,
        "observaciones": "Operaciones en lote por script de prueba",
    }

    response = requests.post(url, json=payload, headers=headers)

    if response.status_code in [200, 400]:
        resultado = response.json()
        if resultado.get("exito"):
            print(f"  ✓ ÉXITO: {resultado['mensaje']}")
            print(f"    Procesadas: {resultado['procesadas']}/{len(operaciones)}")
            if resultado["detalles"]:
                for detalle in resultado["detalles"]:
                    if detalle.get("exito"):
                        print(
                            f"    • {detalle['codigo']}: {detalle['stock_anterior']} → {detalle['stock_posterior']} ({detalle['tipo']})"
                        )
        else:
            print(f"  ✗ ERROR: {resultado['mensaje']}")
            if "detalles" in resultado:
                for det in resultado.get("detalles", [])[:2]:
                    if not det.get("exito"):
                        print(f"    - Error: {det.get('error', 'Desconocido')}")
    else:
        print(f"  ✗ Error HTTP: {response.status_code}")

    print("  ✓ Prueba de stock completada\n")


def main():
    """Ejecuta todas las pruebas"""
    print("=" * 60)
    print("PRUEBAS DE OPERACIONES EN LOTE (TAREA 4)")
    print("=" * 60)
    print()

    # Obtener token
    token = obtener_token()
    if not token:
        print("\n✗ No se pudo obtener token. Abortando.")
        return

    # Ejecutar pruebas
    try:
        test_bulk_requisiciones(token)
        test_bulk_ordenes(token)
        test_bulk_stock(token)

        print("=" * 60)
        print("✓ PRUEBAS COMPLETADAS")
        print("=" * 60)
        print("\nResumen de endpoints probados:")
        print("  ✓ POST /api/requisiciones/bulk/cambiar-estado")
        print("  ✓ POST /api/compras/bulk/cambiar-estado")
        print("  ✓ POST /api/inventario/bulk/movimientos-stock")
        print("\nPróximos pasos:")
        print("  1. Integrar checkboxes en las tablas de UI")
        print("  2. Agregar botones 'Cambiar estado seleccionados'")
        print("  3. Implementar dialogo de confirmación")
        print("  4. Mostrar resultado de operación en lote")

    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
