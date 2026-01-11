#!/usr/bin/env python
"""
Script de Testing - Validación de Trazabilidad de Inventario
Verifica que: Stock = Inventario Inicial + Órdenes Compra - Requisiciones Entregadas
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:5000"


def login():
    """Obtener token de autenticación"""
    print("\n[1] Autenticando...")
    r = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"username": "admin", "password": "admin123"},
        timeout=5,
    )

    if r.status_code != 200:
        print(f"  ✗ Error de login: {r.status_code}")
        return None

    token = r.json()["access_token"]
    print(f"  ✓ Token obtenido")
    return token


def get_productos(token, limit=5):
    """Obtener listado de productos"""
    print(f"\n[2] Obteniendo {limit} primeros productos...")
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(
        f"{BASE_URL}/api/inventario/productos?per_page={limit}",
        headers=headers,
        timeout=5,
    )

    if r.status_code != 200:
        print(f"  ✗ Error: {r.status_code}")
        return []

    productos = r.json().get("data", [])
    print(f"  ✓ {len(productos)} productos obtenidos")

    for p in productos[:3]:
        print(f"     - {p['nombre']} (SKU: {p['sku']}, Stock: {p['stock_actual']})")

    return productos


def verificar_trazabilidad(token, producto_id):
    """Verificar trazabilidad de un producto"""
    print(f"\n[3] Verificando trazabilidad del producto {producto_id}...")
    headers = {"Authorization": f"Bearer {token}"}

    r = requests.get(
        f"{BASE_URL}/api/reportes/trazabilidad-inventario/{producto_id}",
        headers=headers,
        timeout=5,
    )

    if r.status_code != 200:
        print(f"  ✗ Error: {r.status_code}")
        return None

    data = r.json().get("trazabilidad", {})

    print(f"  ✓ Trazabilidad obtenida:")
    print(f"     Producto: {data.get('producto_nombre')}")
    print(f"     Inventario Inicial: {data['componentes']['inventario_inicial']}")
    print(f"     + Entradas (Compras): {data['componentes']['entradas_compras']}")
    print(
        f"     - Salidas (Requisiciones): {data['componentes']['salidas_requisiciones']}"
    )
    print(f"     ± Ajustes: {data['componentes']['ajustes_manuales']}")
    print(f"     = Stock Calculado: {data['stock_calculado']}")
    print(f"     Stock en BD: {data['stock_actual_bd']}")
    print(f"     Diferencia: {data['diferencia']}")
    print(f"     Estado: {data['estado']} {'✓' if data['sincronizado'] else '⚠'}")

    return data


def verificar_todos(token):
    """Verificar sincronización de todos los productos"""
    print(f"\n[4] Verificando sincronización de TODOS los productos...")
    headers = {"Authorization": f"Bearer {token}"}

    r = requests.get(
        f"{BASE_URL}/api/reportes/verificar-inventario-todos",
        headers=headers,
        timeout=5,
    )

    if r.status_code != 200:
        print(f"  ✗ Error: {r.status_code}")
        return None

    data = r.json().get("verificacion", {})

    print(f"  ✓ Verificación completada:")
    print(f"     Total de productos: {data['total_productos']}")
    print(f"     Sincronizados: {data['sincronizados']}")
    print(f"     Con inconsistencias: {len(data['inconsistentes'])}")

    if data["inconsistentes"]:
        print(f"\n     ⚠️  Productos con problemas:")
        for prod in data["inconsistentes"][:5]:
            print(f"        - {prod['producto']} (SKU: {prod['sku']})")
            print(
                f"          Stock BD: {prod['stock_bd']}, Calculado: {prod['stock_calculado']}"
            )
            print(f"          Diferencia: {prod['diferencia']}")

    return data


def obtener_reporte_trazabilidad(token, producto_id):
    """Obtener reporte detallado de trazabilidad"""
    print(f"\n[5] Obteniendo reporte detallado del producto {producto_id}...")
    headers = {"Authorization": f"Bearer {token}"}

    r = requests.get(
        f"{BASE_URL}/api/reportes/trazabilidad-producto/{producto_id}",
        headers=headers,
        timeout=5,
    )

    if r.status_code != 200:
        print(f"  ✗ Error: {r.status_code}")
        return None

    data = r.json().get("reporte", {})

    producto = data.get("producto", {})
    historial = data.get("historial", [])

    print(f"  ✓ Reporte obtenido:")
    print(f"     Producto: {producto.get('nombre')} ({producto.get('sku')})")
    print(f"     Stock Actual: {producto.get('stock_actual')}")
    print(f"     Stock Calculado: {data.get('stock_final_calculado')}")
    print(f"     Total de movimientos: {data.get('total_movimientos')}")

    if historial:
        print(f"\n     Últimos 5 movimientos:")
        for mov in historial[-5:]:
            print(
                f"        {mov['fecha']} | {mov['tipo']:8} | {mov['cantidad']:>8} | Stock: {mov['stock_acumulado']:>8} | {mov['referencia']}"
            )

    return data


def sincronizar_producto(token, producto_id):
    """Sincronizar un producto específico"""
    print(f"\n[6] Sincronizando producto {producto_id}...")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    r = requests.post(
        f"{BASE_URL}/api/reportes/sincronizar-inventario",
        headers=headers,
        json={"producto_id": producto_id},
        timeout=5,
    )

    if r.status_code != 200:
        print(f"  ✗ Error: {r.status_code}")
        return None

    data = r.json().get("resultado", {})

    if data.get("status") == "sincronizado":
        print(f"  ✓ Producto sincronizado:")
        print(f"     {data['producto']}")
        print(f"     Stock anterior: {data['stock_anterior']}")
        print(f"     Stock nuevo: {data['stock_nuevo']}")
        print(f"     Diferencia corregida: {data['diferencia_corregida']}")
    else:
        print(f"  ✓ Producto ya estaba sincronizado")
        print(f"     {data['producto']}")
        print(f"     Diferencia: {data['diferencia']}")

    return data


def main():
    """Ejecutar todas las pruebas"""
    print("=" * 70)
    print("VALIDACIÓN - TRAZABILIDAD DE INVENTARIO")
    print("Fórmula: Stock = Inv.Inicial + Órdenes Compra - Requisiciones")
    print("=" * 70)

    # 1. Login
    token = login()
    if not token:
        print("\n✗ No se puede continuar sin autenticación")
        return

    # 2. Obtener productos
    productos = get_productos(token, limit=10)
    if not productos:
        print("\n✗ No hay productos disponibles")
        return

    # 3. Verificar trazabilidad de un producto
    if len(productos) > 0:
        producto_id = productos[0]["id"]
        trazabilidad = verificar_trazabilidad(token, producto_id)

        # 4. Obtener reporte detallado
        if trazabilidad:
            reportar = obtener_reporte_trazabilidad(token, producto_id)

            # 5. Si hay inconsistencia, sincronizar
            if not trazabilidad["sincronizado"]:
                sync = sincronizar_producto(token, producto_id)

    # 6. Verificar todos los productos
    verificar_todos(token)

    print("\n" + "=" * 70)
    print("✓ VALIDACIÓN COMPLETADA")
    print("=" * 70)
    print("\nPróximos pasos:")
    print("1. Revisar los endpoints en POST /api/reportes/sincronizar-inventario")
    print("2. Ejecutar sincronización de productos con inconsistencias")
    print("3. Validar que las órdenes de compra generen movimientos ENTRADA")
    print("4. Validar que las requisiciones generen movimientos SALIDA")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n✗ Error general: {e}")
        import traceback

        traceback.print_exc()
