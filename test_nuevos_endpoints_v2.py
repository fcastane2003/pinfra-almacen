#!/usr/bin/env python3
"""
Test de los 4 nuevos endpoints del módulo Reportes
"""

import sys
import os
import json
from datetime import datetime, timedelta

# Agregar ruta del proyecto
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Importar la app
from app import create_app, db
from flask_jwt_extended import create_access_token


def test_endpoints():
    """Test los 4 nuevos endpoints"""

    print("\n" + "=" * 70)
    print("TESTING DE NUEVOS ENDPOINTS REPORTES (VERSIÓN 2)")
    print("=" * 70 + "\n")

    # Crear app
    app = create_app("testing")
    app.config["TESTING"] = True

    with app.app_context():
        # Crear token JWT válido para tests
        token = create_access_token(identity="test_user")

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

        with app.test_client() as client:

            # TEST 1: GET /api/reportes/lotes-fifo
            print("TEST 1: GET /api/reportes/lotes-fifo")
            print("-" * 70)
            try:
                response = client.get(
                    "/api/reportes/lotes-fifo?page=1&per_page=10", headers=headers
                )
                print(f"Status Code: {response.status_code}")

                if response.status_code == 200:
                    data = response.get_json()
                    print(f"✓ Endpoint respondió correctamente")
                    print(f"  - Total registros: {data.get('total', 0)}")
                    print(f"  - Registros en página: {len(data.get('data', []))}")
                    if data.get("data"):
                        print(
                            f"  - Primer lote: {data['data'][0].get('lote_id', 'N/A')}"
                        )
                else:
                    print(f"✗ Error: {response.get_json()}")
            except Exception as e:
                print(f"✗ Error: {str(e)}")

            print("\n")

            # TEST 2: GET /api/reportes/movimientos-detallados
            print("TEST 2: GET /api/reportes/movimientos-detallados")
            print("-" * 70)
            try:
                response = client.get(
                    "/api/reportes/movimientos-detallados?page=1&per_page=10",
                    headers=headers,
                )
                print(f"Status Code: {response.status_code}")

                if response.status_code == 200:
                    data = response.get_json()
                    print(f"✓ Endpoint respondió correctamente")
                    print(f"  - Total movimientos: {data.get('total', 0)}")
                    print(f"  - Movimientos en página: {len(data.get('data', []))}")
                    if data.get("data"):
                        print(
                            f"  - Primer movimiento: {data['data'][0].get('tipo', 'N/A')}"
                        )
                else:
                    print(f"✗ Error: {response.get_json()}")
            except Exception as e:
                print(f"✗ Error: {str(e)}")

            print("\n")

            # TEST 3: GET /api/reportes/balance-financiero
            print("TEST 3: GET /api/reportes/balance-financiero")
            print("-" * 70)
            try:
                response = client.get(
                    "/api/reportes/balance-financiero?dias=30", headers=headers
                )
                print(f"Status Code: {response.status_code}")

                if response.status_code == 200:
                    data = response.get_json()
                    print(f"✓ Endpoint respondió correctamente")
                    print(f"  - Período (días): {data.get('periodo_dias', 'N/A')}")
                    print(
                        f"  - Total entradas: ${data.get('entradas', {}).get('subtotal', 0):.2f}"
                    )
                    print(
                        f"  - Total salidas: ${data.get('salidas', {}).get('valor_total', 0):.2f}"
                    )
                    print(
                        f"  - Valor inventario: ${data.get('inventario_actual', {}).get('valor_total', 0):.2f}"
                    )
                    print(
                        f"  - Equilibrio: {data.get('variacion', {}).get('equilibrio', 'N/A')}"
                    )
                else:
                    print(f"✗ Error: {response.get_json()}")
            except Exception as e:
                print(f"✗ Error: {str(e)}")

            print("\n")

            # TEST 4: GET /api/reportes/kpis
            print("TEST 4: GET /api/reportes/kpis")
            print("-" * 70)
            try:
                response = client.get("/api/reportes/kpis", headers=headers)
                print(f"Status Code: {response.status_code}")

                if response.status_code == 200:
                    data = response.get_json()
                    print(f"✓ Endpoint respondió correctamente")
                    print(
                        f"  - Rotación inventario: {data.get('rotacion_inventario', {}).get('valor', 0):.2f} ({data.get('rotacion_inventario', {}).get('estado', 'N/A')})"
                    )
                    print(
                        f"  - Días inventario: {data.get('dias_inventario', {}).get('valor', 0):.2f} ({data.get('dias_inventario', {}).get('estado', 'N/A')})"
                    )
                    print(
                        f"  - Tasa entrega: {data.get('tasa_entrega', {}).get('valor', 0):.2f}% ({data.get('tasa_entrega', {}).get('estado', 'N/A')})"
                    )
                    print(
                        f"  - Total unidades: {data.get('total_unidades', {}).get('valor', 0)}"
                    )
                    print(
                        f"  - Total productos: {data.get('total_productos', {}).get('valor', 0)}"
                    )
                else:
                    print(f"✗ Error: {response.get_json()}")
            except Exception as e:
                print(f"✗ Error: {str(e)}")

            print("\n")

    print("=" * 70)
    print("TESTING COMPLETADO")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    test_endpoints()
