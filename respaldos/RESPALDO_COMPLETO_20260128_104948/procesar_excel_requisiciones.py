#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para procesar el Excel de 29 requisiciones pendientes
- Valida que todas existan en el sistema
- Las marca como ENTREGADAS
- Hace revisión final de cifras
"""

import sys
import os
import logging
import openpyxl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

logging.disable(logging.CRITICAL)
os.environ["FLASK_ENV"] = "production"

from app import create_app, db
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.inventario import Producto, MovimientoInventario
from src.models.compras import OrdenCompraDetalle


def procesar_excel_requisiciones():
    app = create_app()
    app.logger.disabled = True

    with app.app_context():
        print("\n" + "=" * 130)
        print("PROCESAR 29 REQUISICIONES DEL EXCEL - PROD-047")
        print("=" * 130)

        # Leer Excel
        ruta_excel = r"Archivos Compartidos\REQ-PENDIENTES.xlsx"

        if not os.path.exists(ruta_excel):
            print(f"\nERROR: Archivo no encontrado en {ruta_excel}")
            return

        wb = openpyxl.load_workbook(ruta_excel)
        ws = wb.active

        requisiciones_excel = []
        for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 1):
            numero_req = row[1]  # Columna REQUISICIÓN
            if numero_req:
                requisiciones_excel.append(numero_req)

        print(f"\nRequisiciones en Excel: {len(requisiciones_excel)}")

        # Obtener PROD-047
        prod = Producto.query.filter_by(sku="PROD-047").first()

        print(f"\nStock ANTES de procesar: {prod.stock_actual}")

        # ========================================================================
        # VALIDACION Y PROCESAMIENTO
        # ========================================================================
        print("\n" + "=" * 130)
        print("VALIDACIÓN Y PROCESAMIENTO")
        print("=" * 130)

        requisiciones_encontradas = 0
        requisiciones_no_encontradas = []
        total_a_descontar = 0

        for idx, num_req in enumerate(requisiciones_excel, 1):
            req = Requisicion.query.filter_by(numero=num_req).first()

            if req:
                requisiciones_encontradas += 1

                # Obtener detalles para PROD-047
                detalle = RequisicionDetalle.query.filter_by(
                    requisicion_id=req.id, producto_id=prod.id
                ).first()

                if detalle:
                    cantidad_solicitada = float(detalle.cantidad_solicitada or 0)
                    cantidad_entregada = float(detalle.cantidad_entregada or 0)

                    if idx <= 15:
                        print(
                            f"  ✓ {idx:2d}. {num_req}: {cantidad_solicitada} unidades"
                        )

                    # Marcar como entregado
                    if cantidad_entregada == 0:
                        detalle.cantidad_entregada = cantidad_solicitada
                        total_a_descontar += cantidad_solicitada
                        db.session.commit()
            else:
                requisiciones_no_encontradas.append(num_req)

        if len(requisiciones_excel) > 15:
            print(f"  ... y {len(requisiciones_excel) - 15} requisiciones más\n")

        print(f"\nResultados:")
        print(
            f"  ✓ Requisiciones encontradas: {requisiciones_encontradas}/{len(requisiciones_excel)}"
        )
        print(f"  Unidades a descontar: {total_a_descontar}")

        if requisiciones_no_encontradas:
            print(
                f"\n  ⚠️  Requisiciones NO encontradas ({len(requisiciones_no_encontradas)}):"
            )
            for num in requisiciones_no_encontradas[:5]:
                print(f"    - {num}")
            if len(requisiciones_no_encontradas) > 5:
                print(f"    ... y {len(requisiciones_no_encontradas) - 5} más")

        # ========================================================================
        # ACTUALIZAR STOCK
        # ========================================================================
        print("\n" + "=" * 130)
        print("ACTUALIZAR STOCK")
        print("=" * 130)

        stock_nuevo = float(prod.stock_actual) - total_a_descontar
        print(f"\nStock actual: {prod.stock_actual}")
        print(f"Descuento: {total_a_descontar}")
        print(f"Stock nuevo: {stock_nuevo}")

        prod.stock_actual = stock_nuevo
        db.session.commit()
        print(f"[OK] Stock actualizado a {prod.stock_actual}")

        # ========================================================================
        # REVISION FINAL COMPLETA
        # ========================================================================
        print("\n" + "=" * 130)
        print("REVISION FINAL COMPLETA - PROD-047")
        print("=" * 130)

        # Inventario Inicial
        mov_inicial = MovimientoInventario.query.filter_by(
            producto_id=prod.id, referencia_tipo="INVENTARIO_INICIAL"
        ).first()
        inventario_inicial = float(mov_inicial.cantidad) if mov_inicial else 0

        # Órdenes de Compra
        ordenes_total = (
            db.session.query(db.func.sum(OrdenCompraDetalle.cantidad))
            .filter_by(producto_id=prod.id)
            .scalar()
            or 0
        )
        ordenes_total = float(ordenes_total)

        # Requisiciones entregadas
        req_detalles = RequisicionDetalle.query.filter_by(producto_id=prod.id).all()
        requisiciones_entregadas = sum(
            float(d.cantidad_entregada or 0) for d in req_detalles
        )
        total_requisiciones = len(set(d.requisicion_id for d in req_detalles))

        # Cálculo
        stock_esperado = inventario_inicial + ordenes_total - requisiciones_entregadas

        print(f"\nCIFRAS VALIDADAS:")
        print(f"  ✓ Inventario Inicial: {inventario_inicial} unidades")
        print(f"  ✓ Órdenes de Compra: {ordenes_total} unidades")
        print(f"  ✓ Requisiciones Entregadas: {requisiciones_entregadas} unidades")
        print(f"    ({total_requisiciones} requisiciones)")
        print(f"  ✓ Stock Esperado: {stock_esperado} unidades")

        print(f"\nSTOCK EN SISTEMA:")
        print(f"  Stock BD: {prod.stock_actual} unidades")
        print(f"  Stock Físico: 42 unidades")
        print(f"  Discrepancia: {abs(prod.stock_actual - 42)} unidades")

        # Validación
        if prod.stock_actual == stock_esperado:
            print(f"\n[✓] CONSISTENCIA VERIFICADA: BD = Esperado = {prod.stock_actual}")
        else:
            print(
                f"\n[⚠️] Inconsistencia detectada: BD ({prod.stock_actual}) ≠ Esperado ({stock_esperado})"
            )

        # Resumen final
        print("\n" + "=" * 130)
        print("RESUMEN FINAL")
        print("=" * 130)
        print(f"\nPRODUCTO: {prod.sku} - {prod.nombre}")
        print(f"\n✓ Inventario Inicial: {inventario_inicial}")
        print(f"✓ Órdenes de Compra: {ordenes_total}")
        print(f"✓ Total Requisiciones: {total_requisiciones}")
        print(f"✓ Unidades Entregadas: {requisiciones_entregadas}")
        print(f"✓ Stock BD: {prod.stock_actual}")
        print(f"✓ Stock Físico: 42")
        print(
            f"\nFórmula: {inventario_inicial} + {ordenes_total} - {requisiciones_entregadas} = {stock_esperado}"
        )
        print("\n" + "=" * 130)


if __name__ == "__main__":
    procesar_excel_requisiciones()
