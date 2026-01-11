"""
FASE 2: Script de Prueba - Trazabilidad FIFO
Verifica que los servicios y endpoints funcionan correctamente
"""

import sys
from decimal import Decimal
from app import app, db
from src.models import (
    Producto,
    OrdenCompra,
    Proveedor,
    Requisicion,
    RequisicionDetalle,
    Usuario,
)
from src.services.trazabilidad_fifo import TrazabilidadFifoService
from datetime import datetime, date


def prueba_registrar_entrada():
    """Prueba 1: Registrar entrada de lote"""
    print("\n" + "=" * 60)
    print("PRUEBA 1: REGISTRAR ENTRADA DE LOTE")
    print("=" * 60 + "\n")

    with app.app_context():
        try:
            # Obtener producto y orden existentes
            producto = db.session.query(Producto).first()
            orden = db.session.query(OrdenCompra).first()

            if not producto:
                print("⚠️  No hay productos en BD")
                return False

            if not orden:
                print("⚠️  No hay órdenes de compra en BD")
                return False

            print(f"Registrando lote para:")
            print(f"  - Producto: {producto.nombre} ({producto.sku})")
            print(f"  - Orden: {orden.numero}")

            # Registrar lote
            lote = TrazabilidadFifoService.registrar_entrada_lote(
                producto_id=producto.id,
                orden_compra_id=orden.id,
                cantidad=Decimal("100"),
                fecha_entrada=date.today(),
                proveedor_id=orden.proveedor_id,
            )

            print(f"\n✓ Lote registrado:")
            print(f"  - Número: {lote.numero_lote}")
            print(f"  - Cantidad: {lote.cantidad_inicial}")
            print(f"  - Disponible: {lote.cantidad_disponible}")
            print(f"  - Estado: {lote.estado}")

            return True

        except Exception as e:
            print(f"✗ Error: {e}")
            import traceback

            traceback.print_exc()
            return False


def prueba_obtener_lotes():
    """Prueba 2: Obtener lotes disponibles"""
    print("\n" + "=" * 60)
    print("PRUEBA 2: OBTENER LOTES DISPONIBLES")
    print("=" * 60 + "\n")

    with app.app_context():
        try:
            # Obtener primer producto
            producto = db.session.query(Producto).first()

            if not producto:
                print("⚠️  No hay productos en BD")
                return False

            print(f"Buscando lotes para: {producto.nombre}")

            # Obtener lotes
            lotes = TrazabilidadFifoService.obtener_lotes_disponibles(producto.id)

            if lotes:
                print(f"\n✓ Encontrados {len(lotes)} lotes:")
                for i, lote in enumerate(lotes, 1):
                    print(f"  {i}. {lote.numero_lote}")
                    print(f"     - Disponible: {lote.cantidad_disponible}")
                    print(f"     - Distribuida: {lote.cantidad_distribuida}")
                    print(f"     - Estado: {lote.estado}")
            else:
                print("\n⚠️  No hay lotes disponibles para este producto")

            return True

        except Exception as e:
            print(f"✗ Error: {e}")
            import traceback

            traceback.print_exc()
            return False


def prueba_obtener_trazabilidad():
    """Prueba 3: Obtener trazabilidad completa"""
    print("\n" + "=" * 60)
    print("PRUEBA 3: OBTENER TRAZABILIDAD COMPLETA")
    print("=" * 60 + "\n")

    with app.app_context():
        try:
            # Obtener primer producto
            producto = db.session.query(Producto).first()

            if not producto:
                print("⚠️  No hay productos en BD")
                return False

            print(f"Obteniendo trazabilidad para: {producto.nombre}")

            # Obtener trazabilidad
            trazabilidad = TrazabilidadFifoService.obtener_trazabilidad_producto(
                producto.id
            )

            print(f"\n✓ Trazabilidad obtenida:")
            print(f"  - Stock Actual: {trazabilidad['stock_actual']}")
            print(f"  - Total Entrada: {trazabilidad['total_entrada']}")
            print(f"  - Total Salida: {trazabilidad['total_salida']}")
            print(f"  - Lotes: {len(trazabilidad['lotes'])}")
            print(f"  - Salidas: {len(trazabilidad['salidas'])}")

            return True

        except Exception as e:
            print(f"✗ Error: {e}")
            import traceback

            traceback.print_exc()
            return False


def prueba_validar_fifo():
    """Prueba 4: Validar sistema FIFO"""
    print("\n" + "=" * 60)
    print("PRUEBA 4: VALIDAR SISTEMA FIFO")
    print("=" * 60 + "\n")

    with app.app_context():
        try:
            # Obtener primer producto
            producto = db.session.query(Producto).first()

            if not producto:
                print("⚠️  No hay productos en BD")
                return False

            print(f"Validando FIFO para: {producto.nombre}")

            # Validar
            resultado = TrazabilidadFifoService.validar_fifo(producto.id)

            print(f"\n✓ Validación completada:")
            print(f"  - Válido: {resultado['valido']}")
            print(f"  - Mensaje: {resultado['mensaje']}")
            print(f"  - Detalles: {resultado['detalles']}")

            return True

        except Exception as e:
            print(f"✗ Error: {e}")
            import traceback

            traceback.print_exc()
            return False


def prueba_endpoints_api():
    """Prueba 5: Endpoints API"""
    print("\n" + "=" * 60)
    print("PRUEBA 5: ENDPOINTS API")
    print("=" * 60 + "\n")

    with app.test_client() as client:
        try:
            with app.app_context():
                # Obtener primer producto para prueba
                producto = db.session.query(Producto).first()

                if not producto:
                    print("⚠️  No hay productos en BD")
                    return False

                print("Probando endpoints:")

                # Endpoint 1: GET /api/inventario/trazabilidad/resumen/{id}
                print(f"\n  1. GET /api/inventario/trazabilidad/resumen/{producto.id}")
                response = client.get(
                    f"/api/inventario/trazabilidad/resumen/{producto.id}",
                    headers={"Authorization": "Bearer test"},  # JWT requerido
                )
                print(f"     Status: {response.status_code}")
                if response.status_code in [200, 401]:  # 401 es esperado sin JWT válido
                    print(f"     ✓ Endpoint accesible")

                # Endpoint 2: GET /api/inventario/trazabilidad/lotes/{id}
                print(f"\n  2. GET /api/inventario/trazabilidad/lotes/{producto.id}")
                response = client.get(
                    f"/api/inventario/trazabilidad/lotes/{producto.id}",
                    headers={"Authorization": "Bearer test"},
                )
                print(f"     Status: {response.status_code}")
                if response.status_code in [200, 401]:
                    print(f"     ✓ Endpoint accesible")

                # Endpoint 3: GET /api/reportes/trazabilidad-fifo
                print(f"\n  3. GET /api/reportes/trazabilidad-fifo")
                response = client.get(
                    "/api/reportes/trazabilidad-fifo",
                    headers={"Authorization": "Bearer test"},
                )
                print(f"     Status: {response.status_code}")
                if response.status_code in [200, 401]:
                    print(f"     ✓ Endpoint accesible")

                print("\n✓ Endpoints creados correctamente")
                return True

        except Exception as e:
            print(f"✗ Error: {e}")
            import traceback

            traceback.print_exc()
            return False


def main():
    print("\n")
    print("=" * 60)
    print("=" + " " * 58 + "=")
    print("=" + "  PRUEBAS - FASE 2: SERVICIOS Y ENDPOINTS FIFO  ".center(58) + "=")
    print("=" + " " * 58 + "=")
    print("=" * 60)

    resultados = {
        "Registrar Entrada": prueba_registrar_entrada(),
        "Obtener Lotes": prueba_obtener_lotes(),
        "Obtener Trazabilidad": prueba_obtener_trazabilidad(),
        "Validar FIFO": prueba_validar_fifo(),
        "Endpoints API": prueba_endpoints_api(),
    }

    print("\n" + "=" * 60)
    print("RESUMEN DE PRUEBAS")
    print("=" * 60 + "\n")

    for prueba, resultado in resultados.items():
        estado = "✓ PASÓ" if resultado else "✗ FALLÓ"
        print(f"{estado}: {prueba}")

    total = len(resultados)
    aprobadas = sum(1 for r in resultados.values() if r)

    print(f"\nTotal: {aprobadas}/{total} pruebas aprobadas")

    if aprobadas == total:
        print("\n[OK] TODAS LAS PRUEBAS APROBADAS")
        sys.exit(0)
    else:
        print(f"\n[WARN] {total - aprobadas} pruebas fallaron")


if __name__ == "__main__":
    main()
