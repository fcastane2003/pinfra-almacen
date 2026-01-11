#!/usr/bin/env python
"""
Test script para validar endpoints de búsqueda avanzada - TASK 2
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:5000/api"
# Try different credentials
CREDENTIALS = [
    ("admin", "admin"),
    ("admin", "123456"),
    ("administrador", "admin"),
]


def obtener_token():
    """Obtener token JWT"""
    for username, password in CREDENTIALS:
        try:
            response = requests.post(
                f"{BASE_URL}/auth/login",
                json={"username": username, "password": password},
            )
            if response.status_code == 200:
                return response.json().get("access_token")
        except:
            pass

    print("❌ No se pudo obtener token con ninguna credencial")
    return None


def test_busqueda_ordenes(token):
    """Test búsqueda avanzada de órdenes de compra"""
    print("\n[TEST 1] Búsqueda de Órdenes de Compra")
    headers = {"Authorization": f"Bearer {token}"}

    # Test 1.1: Sin filtros
    response = requests.get(f"{BASE_URL}/compras/busqueda/ordenes", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"  ✓ Total órdenes: {data.get('total', 0)}")
    else:
        print(f"  ❌ Error: {response.status_code}")

    # Test 1.2: Con filtro por estado
    response = requests.get(
        f"{BASE_URL}/compras/busqueda/ordenes?estado=Pendiente", headers=headers
    )
    if response.status_code == 200:
        data = response.json()
        print(f"  ✓ Órdenes Pendientes: {data.get('total', 0)}")
    else:
        print(f"  ❌ Error: {response.status_code}")


def test_busqueda_requisiciones(token):
    """Test búsqueda avanzada de requisiciones"""
    print("\n[TEST 2] Búsqueda de Requisiciones")
    headers = {"Authorization": f"Bearer {token}"}

    # Test 2.1: Sin filtros
    response = requests.get(
        f"{BASE_URL}/requisiciones/busqueda/requisiciones", headers=headers
    )
    if response.status_code == 200:
        data = response.json()
        print(f"  ✓ Total requisiciones: {data.get('total', 0)}")
    else:
        print(f"  ❌ Error: {response.status_code}")

    # Test 2.2: Con filtro por estado
    response = requests.get(
        f"{BASE_URL}/requisiciones/busqueda/requisiciones?estado=Aprobada",
        headers=headers,
    )
    if response.status_code == 200:
        data = response.json()
        print(f"  ✓ Requisiciones Aprobadas: {data.get('total', 0)}")
    else:
        print(f"  ❌ Error: {response.status_code}")


def test_busqueda_productos(token):
    """Test búsqueda avanzada de productos"""
    print("\n[TEST 3] Búsqueda de Productos")
    headers = {"Authorization": f"Bearer {token}"}

    # Test 3.1: Sin filtros
    response = requests.get(
        f"{BASE_URL}/inventario/busqueda/productos", headers=headers
    )
    if response.status_code == 200:
        data = response.json()
        print(f"  ✓ Total productos: {data.get('total', 0)}")
    else:
        print(f"  ❌ Error: {response.status_code}")

    # Test 3.2: Con búsqueda por texto
    response = requests.get(
        f"{BASE_URL}/inventario/busqueda/productos?texto=TUBO", headers=headers
    )
    if response.status_code == 200:
        data = response.json()
        print(f"  ✓ Productos con 'TUBO': {data.get('total', 0)}")
    else:
        print(f"  ❌ Error: {response.status_code}")


def test_busqueda_proveedores(token):
    """Test búsqueda avanzada de proveedores"""
    print("\n[TEST 4] Búsqueda de Proveedores")
    headers = {"Authorization": f"Bearer {token}"}

    response = requests.get(f"{BASE_URL}/compras/busqueda/proveedores", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"  ✓ Total proveedores: {data.get('total', 0)}")
    else:
        print(f"  ❌ Error: {response.status_code}")


def test_busqueda_facturas(token):
    """Test búsqueda avanzada de facturas"""
    print("\n[TEST 5] Búsqueda de Facturas")
    headers = {"Authorization": f"Bearer {token}"}

    response = requests.get(f"{BASE_URL}/compras/busqueda/facturas", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"  ✓ Total facturas: {data.get('total', 0)}")
    else:
        print(f"  ❌ Error: {response.status_code}")


def test_busqueda_movimientos(token):
    """Test búsqueda avanzada de movimientos"""
    print("\n[TEST 6] Búsqueda de Movimientos de Inventario")
    headers = {"Authorization": f"Bearer {token}"}

    # Test 6.1: Sin filtros
    response = requests.get(
        f"{BASE_URL}/inventario/busqueda/movimientos", headers=headers
    )
    if response.status_code == 200:
        data = response.json()
        print(f"  ✓ Total movimientos: {data.get('total', 0)}")
    else:
        print(f"  ❌ Error: {response.status_code}")

    # Test 6.2: Con filtro por tipo
    response = requests.get(
        f"{BASE_URL}/inventario/busqueda/movimientos?tipo_movimiento=Entrada",
        headers=headers,
    )
    if response.status_code == 200:
        data = response.json()
        print(f"  ✓ Movimientos Entrada: {data.get('total', 0)}")
    else:
        print(f"  ❌ Error: {response.status_code}")


def test_opciones_filtro(token):
    """Test obtener opciones disponibles para filtros"""
    print("\n[TEST 7] Opciones de Filtro")
    headers = {"Authorization": f"Bearer {token}"}

    response = requests.get(
        f"{BASE_URL}/compras/busqueda/opciones-filtro", headers=headers
    )
    if response.status_code == 200:
        data = response.json()
        print(f"  ✓ Estados OC: {len(data.get('estados_oc', []))}")
        print(f"  ✓ Estados Requisición: {len(data.get('estados_requisicion', []))}")
        print(f"  ✓ Estados Factura: {len(data.get('estados_factura', []))}")
        print(f"  ✓ Urgencias: {len(data.get('urgencias', []))}")
        print(f"  ✓ Proveedores disponibles: {len(data.get('proveedores', []))}")
    else:
        print(f"  ❌ Error: {response.status_code}")


def main():
    print("=" * 70)
    print("TEST: BÚSQUEDA AVANZADA - TASK 2")
    print("=" * 70)

    # Obtener token
    print("\n[SETUP] Obteniendo token JWT...")
    token = obtener_token()
    if not token:
        print("❌ No se pudo obtener token. Abortando...")
        return

    print(f"✓ Token obtenido")

    # Ejecutar tests
    test_busqueda_ordenes(token)
    test_busqueda_requisiciones(token)
    test_busqueda_productos(token)
    test_busqueda_proveedores(token)
    test_busqueda_facturas(token)
    test_busqueda_movimientos(token)
    test_opciones_filtro(token)

    print("\n" + "=" * 70)
    print("✓ TESTS COMPLETADOS")
    print("=" * 70)


if __name__ == "__main__":
    main()
