#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FASE 2 - Prueba de Integración Frontend-Backend
Verifica que los endpoints de trazabilidad funcionen correctamente
"""

import requests
import json
from datetime import datetime

# Configuración
BASE_URL = "http://localhost:5000"
TOKEN = None  # Se obtiene durante login


class TestIntegracionFase2:
    """Pruebas de integración para FASE 2"""

    @staticmethod
    def obtener_token():
        """Obtener token de autenticación"""
        response = requests.post(
            f"{BASE_URL}/api/login", json={"usuario": "Admin", "contrasena": "123456"}
        )
        if response.status_code == 200:
            return response.json().get("token")
        return None

    @staticmethod
    def obtener_productos(token):
        """Obtener lista de productos para prueba"""
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/api/inventario/productos", headers=headers)
        if response.status_code == 200:
            return response.json().get("data", [])
        return []

    @staticmethod
    def obtener_trazabilidad(producto_id, token):
        """Obtener datos de trazabilidad para un producto"""
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"{BASE_URL}/api/inventario/trazabilidad/resumen/{producto_id}",
            headers=headers,
        )
        print(f"\n📊 Trazabilidad para Producto {producto_id}:")
        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                print(f"✅ Datos obtenidos exitosamente")
                print(f"\nResumen:")
                print(f"  - Stock Actual: {data['data'].get('stock_actual', 0)}")
                print(
                    f"  - Lotes Disponibles: {len(data['data'].get('lotes_disponibles', []))}"
                )
                print(
                    f"  - Entradas Recientes: {len(data['data'].get('entradas_recientes', []))}"
                )
                print(
                    f"  - Salidas Recientes: {len(data['data'].get('salidas_recientes', []))}"
                )

                # Mostrar lotes
                lotes = data["data"].get("lotes_disponibles", [])
                if lotes:
                    print(f"\n📦 Lotes FIFO:")
                    for lote in lotes[:3]:  # Mostrar primeros 3
                        print(
                            f"  - {lote.get('numero_lote')}: {lote.get('cantidad_registrada')} unidades"
                        )

                return True
            else:
                print(f"⚠️  {data.get('message', 'Sin datos')}")
                return False
        else:
            print(f"❌ Error: {response.text}")
            return False


def main():
    """Ejecutar pruebas"""
    print("\n" + "=" * 60)
    print("PRUEBA DE INTEGRACIÓN FASE 2 - Frontend + Backend")
    print("=" * 60)

    # 1. Obtener token
    print("\n🔐 Obteniendo token de autenticación...")
    token = TestIntegracionFase2.obtener_token()
    if not token:
        print("❌ No se pudo obtener token")
        return
    print("✅ Token obtenido")

    # 2. Obtener productos
    print("\n📋 Obteniendo lista de productos...")
    productos = TestIntegracionFase2.obtener_productos(token)
    if not productos:
        print("⚠️  No hay productos disponibles")
        return
    print(f"✅ {len(productos)} productos encontrados")

    # 3. Probar trazabilidad para cada producto
    print("\n🔍 Probando endpoint de trazabilidad...")
    for producto in productos[:3]:  # Probar con primeros 3 productos
        TestIntegracionFase2.obtener_trazabilidad(producto["id"], token)

    print("\n" + "=" * 60)
    print("✅ PRUEBA COMPLETADA")
    print("=" * 60)
    print("\nPróximos pasos:")
    print("1. Acceder a http://localhost:5000")
    print("2. Login como usuario (Admin/123456)")
    print("3. Ir a módulo Inventario")
    print("4. Hacer clic en 'Ver' en un producto")
    print("5. Hacer clic en pestaña 'Trazabilidad FIFO'")
    print("6. Verificar que se carguen los datos correctamente")
    print("\n")


if __name__ == "__main__":
    main()
