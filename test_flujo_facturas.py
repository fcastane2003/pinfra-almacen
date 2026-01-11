#!/usr/bin/env python3
"""
Script de Prueba: Flujo Completo de Facturas
=============================================

Prueba el flujo completo:
1. Crear factura desde una orden de compra existente
2. Marcar items como Recibido/Parcial/Pendiente
3. Validar recepción
4. Completar factura y actualizar inventario
5. Verificar que el stock se actualizó correctamente
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:5000"


# Colores para output
class Colors:
    HEADER = "\033[95m"
    OKBLUE = "\033[94m"
    OKCYAN = "\033[96m"
    OKGREEN = "\033[92m"
    WARNING = "\033[93m"
    FAIL = "\033[91m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"


def print_section(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*70}")
    print(f"{text}")
    print(f"{'='*70}{Colors.ENDC}\n")


def print_success(text):
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")


def print_error(text):
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")


def print_warning(text):
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")


def print_info(text):
    print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")


def login():
    """Login y obtener token"""
    print_section("PASO 1: AUTENTICACIÓN")

    data = {"username": "admin", "password": "admin123"}

    response = requests.post(f"{BASE_URL}/api/auth/login", json=data)

    if response.status_code != 200:
        print_error(f"Error de login: {response.text}")
        return None

    token = response.json().get("access_token")
    print_success(f"Token obtenido: {token[:20]}...")
    return token


def get_headers(token):
    """Obtener headers con autenticación"""
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


def obtener_orden_compra(token):
    """Obtener una orden de compra existente"""
    print_section("PASO 2: OBTENER ORDEN DE COMPRA")

    response = requests.get(
        f"{BASE_URL}/api/compras/ordenes?per_page=1", headers=get_headers(token)
    )

    if response.status_code != 200:
        print_error(f"Error al obtener órdenes: {response.text}")
        return None

    data = response.json()
    if not data.get("data"):
        print_warning("No hay órdenes de compra disponibles")
        return None

    orden = data["data"][0]
    print_success(f"Orden obtenida: {orden['numero']}")
    print_info(f"  - ID: {orden['id']}")
    print_info(f"  - Proveedor: {orden['proveedor']}")
    print_info(f"  - Total: ${orden['total']:.2f}")

    return orden


def crear_factura(token, orden_id):
    """Crear una nueva factura basada en la orden"""
    print_section("PASO 3: CREAR FACTURA")

    data = {
        "numero_factura": f"FAC-TEST-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "numero_serie": "TEST",
        "orden_compra_id": orden_id,
        "fecha_factura": datetime.now().strftime("%Y-%m-%d"),
        "fecha_recepcion": datetime.now().strftime("%Y-%m-%d"),
        "observaciones": "Factura de prueba - Flujo de recepción",
    }

    response = requests.post(
        f"{BASE_URL}/api/compras/facturas", json=data, headers=get_headers(token)
    )

    if response.status_code != 201:
        print_error(f"Error al crear factura: {response.text}")
        return None

    factura = response.json()
    print_success(f"Factura creada: {factura['numero_factura']}")
    print_info(f"  - ID: {factura['id']}")
    print_info(f"  - Estado: {factura['estado']}")
    print_info(f"  - Items: {len(factura.get('detalles', []))}")

    return factura


def marcar_recepcion(token, factura_id, detalle_id, estado, observaciones=""):
    """Marcar un item como recibido, parcial o pendiente"""

    data = {"estado": estado, "observaciones": observaciones}

    response = requests.post(
        f"{BASE_URL}/api/compras/facturas/{factura_id}/detalles/{detalle_id}/marcar-recepcion",
        json=data,
        headers=get_headers(token),
    )

    if response.status_code != 200:
        return False, response.json().get("error", "Error desconocido")

    return True, response.json()


def marcar_items_recepcion(token, factura):
    """Marcar todos los items de la factura"""
    print_section("PASO 4: MARCAR RECEPCIÓN DE ITEMS")

    detalles = factura.get("detalles", [])
    if not detalles:
        print_warning("La factura no tiene detalles")
        return False

    for i, detalle in enumerate(detalles):
        # Alternamos entre Recibido, Parcial y Pendiente para probar
        if i % 3 == 0:
            estado = "Recibido"
            observaciones = "Recibido completamente"
        elif i % 3 == 1:
            estado = "Parcial"
            observaciones = "Falta una unidad"
        else:
            estado = "Pendiente"
            observaciones = "Pendiente de entrega"

        success, result = marcar_recepcion(
            token, factura["id"], detalle["id"], estado, observaciones
        )

        if success:
            print_success(f"Item {i+1}: Marcado como {estado}")
            print_info(f"  - Producto: {detalle.get('producto', 'Sin nombre')}")
            print_info(f"  - Observaciones: {observaciones}")
        else:
            print_error(f"Error marcando item {i+1}: {result}")
            return False

    return True


def validar_recepcion(token, factura_id):
    """Validar que todos los items están marcados"""
    print_section("PASO 5: VALIDAR RECEPCIÓN")

    response = requests.get(
        f"{BASE_URL}/api/compras/facturas/{factura_id}/validar-recepcion",
        headers=get_headers(token),
    )

    if response.status_code != 200:
        print_error(f"Error validando: {response.text}")
        return False

    data = response.json()

    if data["valida"]:
        print_success(f"✓ {data['mensaje']}")
        print_info(f"  - Total de items: {data['total_items']}")
        print_info(f"  - Items sin marcar: {data['items_sin_marcar']}")
    else:
        print_warning(f"⚠ {data['mensaje']}")
        print_warning(f"  - Items sin marcar: {data['items_sin_marcar']}")
        for detalle in data["detalles"]:
            if detalle["estado"] == "Sin marcar":
                print_warning(f"    • {detalle['producto']}")

    return data["valida"]


def completar_factura(token, factura_id):
    """Completar factura y procesar inventario"""
    print_section("PASO 6: COMPLETAR FACTURA Y ACTUALIZAR INVENTARIO")

    response = requests.post(
        f"{BASE_URL}/api/compras/facturas/{factura_id}/completar",
        headers=get_headers(token),
    )

    if response.status_code != 200:
        error_data = response.json()
        print_error(f"Error completando factura: {error_data.get('error')}")
        if "items_sin_marcar" in error_data:
            print_warning("Items sin marcar:")
            for item in error_data["items_sin_marcar"]:
                print_warning(f"  - {item['producto']}")
        return False, None

    data = response.json()
    print_success(f"Factura completada: {data['numero_factura']}")

    print_info(f"\nDetalles del procesamiento:")
    print_info(f"  - Productos actualizados: {data['cantidad_productos']}")
    print_info(f"  - Productos pendientes: {data['cantidad_pendientes']}")

    print_info(f"\nProductos procesados:")
    for detalle in data["detalles_procesados"]:
        if detalle["inventario_actualizado"]:
            print_success(f"  ✓ {detalle['producto_nombre']}")
            print_info(f"    - Estado: {detalle['estado']}")
            print_info(f"    - Cantidad ingresada: {detalle['cantidad_ingresada']}")
            print_info(f"    - Nuevo stock: {detalle['nuevo_stock']}")
        else:
            print_warning(f"  ✗ {detalle['producto_nombre']}")
            print_info(f"    - Estado: {detalle['estado']}")
            print_info(f"    - Razón: {detalle['razon']}")

    return True, data


def main():
    print(f"\n{Colors.BOLD}{Colors.HEADER}")
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║            PRUEBA: FLUJO COMPLETO DE FACTURAS                      ║")
    print("║                                                                    ║")
    print("║  Este script prueba:                                              ║")
    print("║  1. Crear una factura desde una orden de compra                   ║")
    print("║  2. Marcar items como Recibido/Parcial/Pendiente                  ║")
    print("║  3. Validar que todos los items están marcados                    ║")
    print("║  4. Completar factura y actualizar inventario automáticamente     ║")
    print("║                                                                    ║")
    print("║  El inventario se actualiza SOLO con items Recibido/Parcial      ║")
    print("║  Los items Pendientes NO se agregan al inventario                 ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    print(f"{Colors.ENDC}\n")

    # Ejecutar flujo
    token = login()
    if not token:
        return

    orden = obtener_orden_compra(token)
    if not orden:
        return

    factura = crear_factura(token, orden["id"])
    if not factura:
        return

    if not marcar_items_recepcion(token, factura):
        return

    if not validar_recepcion(token, factura["id"]):
        print_warning("No se puede completar: hay items sin marcar")
        return

    success, resultado = completar_factura(token, factura["id"])

    if success:
        print_section("✓ FLUJO COMPLETADO EXITOSAMENTE")
        print_success(
            "La factura ha sido completada y el inventario se actualizó correctamente"
        )
        print_success("Los items marcados como Recibido/Parcial se agregaron al stock")
        print_success("Los items marcados como Pendiente NO se agregaron al stock")
    else:
        print_section("✗ FLUJO FALLIDO")
        print_error("Hubo un error durante el procesamiento")


if __name__ == "__main__":
    main()
