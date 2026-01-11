#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Auditar integridad de datos de inventario
Validar que: INVENTARIO_FINAL = INVENTARIO_INICIAL + COMPRAS - REQUISICIONES_ENTREGADAS
"""

import sys
from src.models import db
from src.models.inventario import Producto, MovimientoInventario
from src.models.compras import OrdenCompra, Factura
from src.models.requisiciones import Requisicion
from datetime import datetime
import json


def audit_inventory_calculations():
    """Auditar cálculos de inventario contra datos reales"""

    print("\n" + "=" * 100)
    print("AUDITORIA DE INTEGRIDAD DE DATOS - CALCULO DE INVENTARIO")
    print("=" * 100 + "\n")

    print("[FORMULA ESPERADA]")
    print(
        "  INVENTARIO FINAL = INVENTARIO INICIAL + ORDENES COMPRA - REQUISICIONES ENTREGADAS"
    )
    print()

    # Obtener todos los productos
    productos = Producto.query.all()

    if not productos:
        print("[ERROR] No hay productos en la base de datos")
        return

    print("[ANALISIS POR PRODUCTO]\n")

    discrepancias = []

    for prod in productos:
        print("Producto: {} - {}".format(prod.codigo, prod.nombre))
        print("  Unidad: {} | Categoria: {}".format(prod.unidad, prod.categoria))

        # Stock actual en BD
        stock_actual = prod.cantidad
        print("  [BD] Stock Actual: {}".format(stock_actual))

        # Inventario inicial (del movimiento inicial o compra inicial)
        inventario_inicial = (
            prod.cantidad_inicial if hasattr(prod, "cantidad_inicial") else 0
        )

        # Sumar todas las compras completadas
        compras_total = 0
        facturas_completadas = Factura.query.filter(
            Factura.estado == "Completada"
        ).all()

        for factura in facturas_completadas:
            # Obtener detalles de la factura (necesita revisar estructura)
            if hasattr(factura, "detalles"):
                for detalle in factura.detalles:
                    if detalle.producto_id == prod.id:
                        compras_total += float(detalle.cantidad or 0)

        print("  [COMPRAS] Total Completado: {}".format(compras_total))

        # Sumar todas las requisiciones entregadas
        requisiciones_entregadas = 0
        requisiciones = Requisicion.query.filter(
            Requisicion.estado == "Entregada"
        ).all()

        for req in requisiciones:
            if hasattr(req, "detalles"):
                for detalle in req.detalles:
                    if detalle.producto_id == prod.id:
                        requisiciones_entregadas += float(detalle.cantidad or 0)

        print("  [REQUISICIONES] Total Entregado: {}".format(requisiciones_entregadas))

        # Calcular inventario esperado
        inventario_esperado = (
            inventario_inicial + compras_total - requisiciones_entregadas
        )
        print(
            "  [ESPERADO] {} + {} - {} = {}".format(
                inventario_inicial,
                compras_total,
                requisiciones_entregadas,
                inventario_esperado,
            )
        )

        # Comparar
        diferencia = stock_actual - inventario_esperado
        if diferencia != 0:
            print(
                "  [ERROR] Discrepancia: {} (Actual: {}, Esperado: {})".format(
                    diferencia, stock_actual, inventario_esperado
                )
            )
            discrepancias.append(
                {
                    "producto": prod.codigo,
                    "nombre": prod.nombre,
                    "actual": stock_actual,
                    "esperado": inventario_esperado,
                    "diferencia": diferencia,
                    "inicial": inventario_inicial,
                    "compras": compras_total,
                    "requisiciones": requisiciones_entregadas,
                }
            )
        else:
            print("  [OK] Stock correcto")

        print()

    # Resumen
    print("\n" + "=" * 100)
    print("RESUMEN DE DISCREPANCIAS")
    print("=" * 100 + "\n")

    if discrepancias:
        print(
            "[ERRORES ENCONTRADOS] {} productos con discrepancias\n".format(
                len(discrepancias)
            )
        )

        for disc in discrepancias:
            print("  {} - {}".format(disc["producto"], disc["nombre"]))
            print("    Stock Actual: {}".format(disc["actual"]))
            print("    Stock Esperado: {}".format(disc["esperado"]))
            print("    Diferencia: {}".format(disc["diferencia"]))
            print(
                "    (Inicial: {} + Compras: {} - Requisiciones: {})".format(
                    disc["inicial"], disc["compras"], disc["requisiciones"]
                )
            )
            print()

        # Exportar a JSON
        with open("auditoria_discrepancias.json", "w", encoding="utf-8") as f:
            json.dump(discrepancias, f, indent=2, ensure_ascii=False)
        print("\n[EXPORTADO] auditoria_discrepancias.json")
    else:
        print("[OK] Todos los productos tienen stock correcto")

    print("\n" + "=" * 100 + "\n")


if __name__ == "__main__":
    from app import create_app

    app = create_app()
    with app.app_context():
        audit_inventory_calculations()
