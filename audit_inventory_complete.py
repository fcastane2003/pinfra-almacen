#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Auditoria COMPLETA de integridad de datos de inventario
FORMULA: INVENTARIO_FINAL = INVENTARIO_INICIAL + COMPRAS_COMPLETADAS - REQUISICIONES_ENTREGADAS
"""

import sys
import json
from datetime import datetime
from decimal import Decimal


def audit_complete():
    """Auditoría completa de datos de inventario"""

    from app import create_app
    from src.models import db
    from src.models.inventario import Producto, MovimientoInventario
    from src.models.compras import OrdenCompra, Factura, FacturaDetalle
    from src.models.requisiciones import Requisicion

    app = create_app()

    with app.app_context():
        print("\n" + "=" * 120)
        print("AUDITORIA COMPLETA DE INTEGRIDAD DE DATOS - INVENTARIO")
        print("=" * 120)
        print("\n[FORMULA ESPERADA]")
        print(
            "STOCK_FINAL = STOCK_INICIAL + COMPRAS_COMPLETADAS - REQUISICIONES_ENTREGADAS\n"
        )

        # Obtener todos los productos
        productos = Producto.query.all()

        if not productos:
            print("[ERROR] No hay productos en la base de datos")
            return

        discrepancias = []
        productos_ok = []

        print("[ANALIZANDO {} PRODUCTOS]...\n".format(len(productos)))

        for prod in productos:
            codigo = (
                prod.sku
                if hasattr(prod, "sku")
                else prod.codigo if hasattr(prod, "codigo") else "N/A"
            )
            nombre = prod.nombre
            stock_actual = float(prod.stock_actual or 0)

            # Obtener inventario inicial
            # Buscar el movimiento más antiguo o la factura inicial
            inventario_inicial = 0

            # Buscar en movimientos de inventario
            movimiento_inicial = (
                MovimientoInventario.query.filter(
                    MovimientoInventario.producto_id == prod.id,
                    MovimientoInventario.tipo == "Entrada",
                )
                .order_by(MovimientoInventario.fecha.asc())
                .first()
            )

            if movimiento_inicial:
                inventario_inicial = float(movimiento_inicial.cantidad or 0)

            # Buscar facturas completadas y sumar
            compras_total = 0
            facturas = Factura.query.filter(Factura.estado == "Completada").all()

            for factura in facturas:
                for detalle in factura.detalles:
                    if detalle.producto_id == prod.id:
                        # Solo contar si el detalle fue procesado (Recibido o Parcial)
                        if detalle.estado in ["Recibido", "Parcial"]:
                            compras_total += float(detalle.cantidad or 0)

            # Buscar requisiciones entregadas y restar
            requisiciones_total = 0
            requisiciones = Requisicion.query.filter(
                Requisicion.estado == "Entregada"
            ).all()

            for req in requisiciones:
                if hasattr(req, "detalles"):
                    for detalle in req.detalles:
                        if detalle.producto_id == prod.id:
                            requisiciones_total += float(
                                detalle.cantidad_entregada or 0
                            )

            # Calcular stock esperado
            stock_esperado = inventario_inicial + compras_total - requisiciones_total
            diferencia = stock_actual - stock_esperado

            # Registrar resultado
            resultado = {
                "codigo": codigo,
                "nombre": nombre,
                "stock_actual_bd": stock_actual,
                "stock_esperado": stock_esperado,
                "diferencia": diferencia,
                "calculo": {
                    "inicial": inventario_inicial,
                    "compras_completadas": compras_total,
                    "requisiciones_entregadas": requisiciones_total,
                    "formula": "{} + {} - {} = {}".format(
                        inventario_inicial,
                        compras_total,
                        requisiciones_total,
                        stock_esperado,
                    ),
                },
            }

            if abs(diferencia) < 0.01:  # Considerar OK si la diferencia es menor a 0.01
                productos_ok.append(resultado)
                print(
                    "[OK] {} | {} | Stock: {}".format(codigo, nombre[:40], stock_actual)
                )
            else:
                discrepancias.append(resultado)
                print(
                    "[ERROR] {} | {} | Actual: {}, Esperado: {}, Dif: {}".format(
                        codigo, nombre[:40], stock_actual, stock_esperado, diferencia
                    )
                )

        # RESUMEN
        print("\n" + "=" * 120)
        print("RESUMEN DE AUDITORIA")
        print("=" * 120 + "\n")

        print("[ESTADISTICAS]")
        print("  Total Productos: {}".format(len(productos)))
        print("  Productos Correctos: {}".format(len(productos_ok)))
        print("  Productos con Discrepancias: {}".format(len(discrepancias)))

        if discrepancias:
            print("\n[PRODUCTOS CON DISCREPANCIAS - DETALLE]\n")

            for disc in discrepancias:
                print("CODIGO: {} - {}".format(disc["codigo"], disc["nombre"]))
                print("  Stock Actual (BD): {}".format(disc["stock_actual_bd"]))
                print("  Stock Esperado: {}".format(disc["stock_esperado"]))
                print("  Diferencia: {}".format(disc["diferencia"]))
                print("  Calculo: {}".format(disc["calculo"]["formula"]))
                print("    - Inventario Inicial: {}".format(disc["calculo"]["inicial"]))
                print(
                    "    - Compras Completadas: {}".format(
                        disc["calculo"]["compras_completadas"]
                    )
                )
                print(
                    "    - Requisiciones Entregadas: {}".format(
                        disc["calculo"]["requisiciones_entregadas"]
                    )
                )
                print()

            # Guardar reporte
            reporte = {
                "fecha_auditoria": datetime.now().isoformat(),
                "total_productos": len(productos),
                "productos_ok": len(productos_ok),
                "productos_discrepancias": len(discrepancias),
                "porcentaje_exactitud": round(
                    (len(productos_ok) / len(productos) * 100), 2
                ),
                "discrepancias": discrepancias,
            }

            with open("auditoria_inventario.json", "w", encoding="utf-8") as f:
                json.dump(reporte, f, indent=2, ensure_ascii=False)

            print("[REPORTE GUARDADO] auditoria_inventario.json")
        else:
            print("\n[OK] TODOS LOS PRODUCTOS TIENEN STOCK CORRECTO")

        print("\n" + "=" * 120 + "\n")


if __name__ == "__main__":
    audit_complete()
