#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para auditar completamente el flujo de PROD-047
Analiza: Inventario Inicial + OC - Requisiciones = Stock Final
"""

import sys
import os
import logging

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

logging.disable(logging.CRITICAL)
os.environ["FLASK_ENV"] = "production"

from app import create_app, db
from src.models.inventario import Producto, MovimientoInventario
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.compras import OrdenCompra, OrdenCompraDetalle
from sqlalchemy import func


def auditar_prod_047():
    app = create_app()
    app.logger.disabled = True

    with app.app_context():
        print("\n" + "=" * 130)
        print("AUDITORIA COMPLETA PROD-047 - Limpiador multiusos (fabuloso g)")
        print("=" * 130)

        prod = Producto.query.filter_by(sku="PROD-047").first()

        if not prod:
            print("\n❌ PROD-047 NO ENCONTRADO")
            return

        print(f"\nPRODUCTO: {prod.sku} - {prod.nombre}")
        print(f"Stock Actual en BD: {prod.stock_actual}")
        print(f"Stock Minimo: {prod.stock_minimo}")
        print(f"Stock Maximo: {prod.stock_maximo}")

        # ========================================================================
        # 1. INVENTARIO INICIAL (del CSV o registrado)
        # ========================================================================
        print("\n" + "=" * 130)
        print("1. INVENTARIO INICIAL")
        print("=" * 130)

        # Buscar movimientos de entrada más antiguos (inventario inicial)
        movimientos_entrada = (
            MovimientoInventario.query.filter(
                MovimientoInventario.producto_id == prod.id,
                MovimientoInventario.tipo.in_(["Entrada", "ENTRADA"]),
            )
            .order_by(MovimientoInventario.fecha.asc())
            .all()
        )

        inventario_inicial = 0
        if movimientos_entrada:
            print(f"\nMovimientos de ENTRADA registrados:")
            for mov in movimientos_entrada[:5]:  # Primeros 5
                print(f"  {mov.fecha}: {mov.cantidad} unidades")
                print(f"    - Tipo: {mov.tipo}")
                print(f"    - Referencia: {mov.referencia_tipo} #{mov.referencia_id}")
                if mov.observaciones:
                    print(f"    - Observaciones: {mov.observaciones}")

            # Calcular total de entradas
            total_entradas = sum(float(m.cantidad) for m in movimientos_entrada)
            print(f"\n  TOTAL ENTRADAS REGISTRADAS: {total_entradas} unidades")
            inventario_inicial = total_entradas
        else:
            print("  Sin movimientos de entrada registrados")

        # ========================================================================
        # 2. ÓRDENES DE COMPRA
        # ========================================================================
        print("\n" + "=" * 130)
        print("2. ÓRDENES DE COMPRA RECIBIDAS")
        print("=" * 130)

        oc_detalles = OrdenCompraDetalle.query.filter_by(producto_id=prod.id).all()
        total_oc = 0

        if oc_detalles:
            print(f"\nTotal OC encontradas: {len(oc_detalles)}\n")
            for idx, detalle in enumerate(oc_detalles, 1):
                orden = OrdenCompra.query.get(detalle.orden_compra_id)
                total_oc += float(detalle.cantidad)
                print(f"  {idx}. OC #{orden.numero}: {detalle.cantidad} unidades")
                print(
                    f"     - Proveedor: {orden.proveedor.nombre if orden.proveedor else 'N/A'}"
                )
                print(f"     - Estado: {orden.estado}")
                print(f"     - Fecha: {orden.fecha_creacion}")
        else:
            print("  Sin órdenes de compra registradas")

        print(f"\n  TOTAL RECIBIDO EN OC: {total_oc} unidades")

        # ========================================================================
        # 3. REQUISICIONES ENTREGADAS
        # ========================================================================
        print("\n" + "=" * 130)
        print("3. REQUISICIONES ENTREGADAS")
        print("=" * 130)

        req_detalles = RequisicionDetalle.query.filter_by(producto_id=prod.id).all()
        total_req_solicitado = 0
        total_req_entregado = 0

        if req_detalles:
            print(f"\nTotal Requisiciones: {len(req_detalles)}\n")
            for idx, detalle in enumerate(req_detalles[:10], 1):  # Primeras 10
                req = detalle.requisicion
                total_req_solicitado += float(detalle.cantidad_solicitada)
                total_req_entregado += float(detalle.cantidad_entregada)
                print(
                    f"  {idx}. REQ #{req.numero}: {detalle.cantidad_solicitada} solicitadas, {detalle.cantidad_entregada} entregadas"
                )
                print(f"     - Estado: {req.estado}")
                print(f"     - Fecha: {req.fecha_solicitud}")

            if len(req_detalles) > 10:
                print(f"  ... y {len(req_detalles) - 10} requisiciones más")
        else:
            print("  Sin requisiciones registradas")

        print(f"\n  TOTAL SOLICITADO: {total_req_solicitado} unidades")
        print(f"  TOTAL ENTREGADO: {total_req_entregado} unidades")

        # ========================================================================
        # 4. TODOS LOS MOVIMIENTOS DE INVENTARIO
        # ========================================================================
        print("\n" + "=" * 130)
        print("4. TODOS LOS MOVIMIENTOS DE INVENTARIO")
        print("=" * 130)

        movimientos = (
            MovimientoInventario.query.filter_by(producto_id=prod.id)
            .order_by(MovimientoInventario.fecha.asc())
            .all()
        )

        print(f"\nTotal movimientos registrados: {len(movimientos)}\n")

        total_entrada = 0
        total_salida = 0

        for mov in movimientos:
            tipo_mov = mov.tipo
            cant = float(mov.cantidad)

            if tipo_mov in ["Entrada", "ENTRADA"]:
                total_entrada += cant
                signo = "+"
            else:
                total_salida += cant
                signo = "-"

            print(f"  {mov.fecha}: {signo}{cant} ({tipo_mov})")
            print(f"    - Referencia: {mov.referencia_tipo} #{mov.referencia_id}")
            if mov.observaciones:
                print(f"    - Observaciones: {mov.observaciones}")

        print(f"\n  TOTAL ENTRADAS (según movimientos): {total_entrada} unidades")
        print(f"  TOTAL SALIDAS (según movimientos): {total_salida} unidades")

        # ========================================================================
        # 5. CÁLCULO Y ANÁLISIS
        # ========================================================================
        print("\n" + "=" * 130)
        print("5. CÁLCULO Y ANÁLISIS FINAL")
        print("=" * 130)

        print(
            f"\nFÓRMULA ESPERADA: Inventario Inicial + OC - Requisiciones Entregadas = Stock Final"
        )
        print(
            f"CÁLCULO: {inventario_inicial} + {total_oc} - {total_req_entregado} = {inventario_inicial + total_oc - total_req_entregado}"
        )

        stock_esperado = inventario_inicial + total_oc - total_req_entregado
        stock_actual = float(prod.stock_actual)

        print(f"\nStock Esperado (según cálculo): {stock_esperado} unidades")
        print(f"Stock en BD: {stock_actual} unidades")
        print(f"DISCREPANCIA EN BD: {stock_actual - stock_esperado:+.0f} unidades")

        print(f"\n\nTU SITUACIÓN ACTUAL:")
        print(f"  - Inventario Físico (reportado): 42 unidades")
        print(f"  - Stock Esperado (calculado): {stock_esperado:.0f} unidades")
        print(f"  - Stock en BD: {stock_actual:.0f} unidades")

        diferencia_fisico = 42 - stock_esperado
        print(f"\n  DIFERENCIA FÍSICA vs ESPERADO: {diferencia_fisico:+.0f} unidades")

        if diferencia_fisico < 0:
            print(
                f"  ⚠️  FALTAN {abs(diferencia_fisico):.0f} unidades en el inventario físico"
            )
        elif diferencia_fisico > 0:
            print(
                f"  ✓ SOBRAN {diferencia_fisico:.0f} unidades en el inventario físico"
            )

        print(f"\n\nRESUMEN DE AJUSTES NECESARIOS:")
        print(
            f"  - Stock en BD vs Esperado: {stock_actual - stock_esperado:+.0f} unidades"
        )
        print(f"  - Físico vs BD: {42 - stock_actual:+.0f} unidades")
        print(f"  - Físico vs Esperado: {42 - stock_esperado:+.0f} unidades")


if __name__ == "__main__":
    try:
        auditar_prod_047()
    except Exception as e:
        print(f"Error: {e}")
        import traceback

        traceback.print_exc()
