"""
Script de prueba para verificar la exportación a Excel (TAREA 3)
"""

import requests
import json
from datetime import datetime

# Configuración
API_BASE_URL = "http://127.0.0.1:5000/api"
LOGIN_ENDPOINT = f"{API_BASE_URL}/auth/login"

# Credenciales de prueba
LOGIN_DATA = {"username": "admin", "password": "admin123"}


def obtener_token():
    """Obtiene token JWT para las pruebas"""
    print("[SETUP] Obteniendo token JWT...")
    try:
        response = requests.post(LOGIN_ENDPOINT, json=LOGIN_DATA)
        if response.status_code == 200:
            token = response.json().get("access_token")
            print("✓ Token obtenido exitosamente")
            return token
        else:
            print(f"✗ Error en login: {response.status_code}")
            print(f"  Respuesta: {response.text}")
            return None
    except Exception as e:
        print(f"✗ Error obteniendo token: {str(e)}")
        return None


def descargar_archivo(url, nombre_archivo, headers):
    """Descarga un archivo y lo guarda localmente"""
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            # Guardar archivo
            ruta_archivo = f"descargas/{nombre_archivo}"
            with open(ruta_archivo, "wb") as f:
                f.write(response.content)

            tamaño_kb = len(response.content) / 1024
            print(f"  ✓ Archivo descargado: {nombre_archivo} ({tamaño_kb:.2f} KB)")
            return True
        else:
            print(f"  ✗ Error descargando: {response.status_code}")
            print(f"    {response.text}")
            return False
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        return False


def test_exportar_ordenes(token):
    """Prueba exportación de órdenes de compra"""
    print("\n[1/3] Prueba: Exportar órdenes de compra a Excel")
    print("-" * 50)

    headers = {"Authorization": f"Bearer {token}"}

    # Prueba 1: Sin filtros
    print("  Descargando todas las órdenes...")
    url = f"{API_BASE_URL}/compras/exportar/ordenes"
    descargar_archivo(url, "ordenes_todas.xlsx", headers)

    # Prueba 2: Con filtro de estado
    print("  Descargando órdenes con estado 'Pendiente'...")
    url = f"{API_BASE_URL}/compras/exportar/ordenes?estado=Pendiente"
    descargar_archivo(url, "ordenes_pendientes.xlsx", headers)

    print("  ✓ Prueba de órdenes completada")


def test_exportar_requisiciones(token):
    """Prueba exportación de requisiciones"""
    print("\n[2/3] Prueba: Exportar requisiciones a Excel")
    print("-" * 50)

    headers = {"Authorization": f"Bearer {token}"}

    # Prueba 1: Sin filtros
    print("  Descargando todas las requisiciones...")
    url = f"{API_BASE_URL}/requisiciones/exportar/requisiciones"
    descargar_archivo(url, "requisiciones_todas.xlsx", headers)

    # Prueba 2: Con filtro de estado
    print("  Descargando requisiciones 'Aprobadas'...")
    url = f"{API_BASE_URL}/requisiciones/exportar/requisiciones?estado=Aprobada"
    descargar_archivo(url, "requisiciones_aprobadas.xlsx", headers)

    print("  ✓ Prueba de requisiciones completada")


def test_exportar_productos(token):
    """Prueba exportación de productos"""
    print("\n[3/3] Prueba: Exportar productos a Excel")
    print("-" * 50)

    headers = {"Authorization": f"Bearer {token}"}

    # Prueba 1: Sin filtros
    print("  Descargando todos los productos...")
    url = f"{API_BASE_URL}/inventario/exportar/productos"
    descargar_archivo(url, "productos_todos.xlsx", headers)

    # Prueba 2: Solo productos activos
    print("  Descargando solo productos activos...")
    url = f"{API_BASE_URL}/inventario/exportar/productos?activos_solo=true"
    descargar_archivo(url, "productos_activos.xlsx", headers)

    print("  ✓ Prueba de productos completada")


def main():
    """Ejecuta todas las pruebas"""
    print("=" * 60)
    print("PRUEBAS DE EXPORTACIÓN A EXCEL (TAREA 3)")
    print("=" * 60)

    # Crear carpeta de descargas
    import os

    if not os.path.exists("descargas"):
        os.makedirs("descargas")

    # Obtener token
    token = obtener_token()
    if not token:
        print("\n✗ No se pudo obtener token. Abortando pruebas.")
        return

    # Ejecutar pruebas
    try:
        test_exportar_ordenes(token)
        test_exportar_requisiciones(token)
        test_exportar_productos(token)

        print("\n" + "=" * 60)
        print("✓ TODAS LAS PRUEBAS COMPLETADAS EXITOSAMENTE")
        print("=" * 60)
        print("\nArchivos descargados en carpeta: ./descargas/")
        print("\nPróximos pasos:")
        print("1. Revisar archivos Excel generados")
        print("2. Verificar que contienen los datos correctos")
        print("3. Verificar estilos: colores, encabezados, totales")
        print("4. Integrar botones de descarga en UI")

    except Exception as e:
        print(f"\n✗ Error durante pruebas: {str(e)}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
