#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para diagnosticar discrepancias en PROD-047
"""

import sys
import os
import logging

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Desactivar logs
logging.disable(logging.CRITICAL)
os.environ["FLASK_ENV"] = "production"

from app import create_app, db
from src.models.inventario import Producto, MovimientoInventario
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.compras import OrdenCompra, OrdenCompraDetalle


def diagnosticar_prod_047():
    app = create_app()
    app.logger.disabled = True

    with app.app_context():
        print("\n" + "=" * 120)
        print("DIAGNOSTICO COMPLETO PROD-047 - Limpiador multiusos (fabuloso)")
        print("=" * 120)

        prod = Producto.query.filter_by(sku="PROD-047").first()

        if not prod:
            print("\n❌ PROD-047 NO ENCONTRADO")
            return

        print(f"\nPRODUCTO: {prod.sku} - {prod.nombre}")
        print(f"Stock Actual en BD: {prod.stock_actual}")
        print(f"Stock Minimo: {prod.stock_minimo}")
        print(f"Stock Maximo: {prod.stock_maximo}")
        print(f"\nTU INVENTARIO FISICO: 42 unidades")

        # ÓRDENES DE COMPRA
        print("\n" + "-" * 120)
        print("ORDENES DE COMPRA")
        print("-" * 120)

        oc_detalles = OrdenCompraDetalle.query.filter_by(producto_id=prod.id).all()
        total_oc = 0

        if oc_detalles:
            for detalle in oc_detalles:
                orden = OrdenCompra.query.get(detalle.orden_compra_id)
                total_oc += detalle.cantidad
                print(f"  OC #{orden.numero}: {detalle.cantidad} unidades")
                print(
                    f"    - Proveedor: {orden.proveedor.nombre if orden.proveedor else 'N/A'}"
                )
                print(f"    - Estado: {orden.estado}")
                print(f"    - Fecha: {orden.fecha_creacion}")
        else:
            print("  Sin órdenes de compra registradas")

        print(f"\n  TOTAL RECIBIDO EN OC: {total_oc} unidades")

        # REQUISICIONES
        print("\n" + "-" * 120)
        print("REQUISICIONES")
        print("-" * 120)

        req_detalles = RequisicionDetalle.query.filter_by(producto_id=prod.id).all()
        total_req_solicitado = 0
        total_req_entregado = 0

        if req_detalles:
            for detalle in req_detalles:
                req = detalle.requisicion
                total_req_solicitado += detalle.cantidad_solicitada
                total_req_entregado += detalle.cantidad_entregada

                print(
                    f"  REQ #{req.numero}: {detalle.cantidad_solicitada} solicitadas, {detalle.cantidad_entregada} entregadas"
                )
                print(f"    - Estado: {req.estado}")
                print(f"    - Fecha Solicitud: {req.fecha_solicitud}")
                print(f"    - Area: {req.area.nombre if req.area else 'N/A'}")
                if req.fecha_entrega:
                    print(f"    - Fecha Entrega: {req.fecha_entrega}")
        else:
            print("  Sin requisiciones registradas")

        print(f"\n  TOTAL SOLICITADO: {total_req_solicitado} unidades")
        print(f"  TOTAL ENTREGADO: {total_req_entregado} unidades")

        # MOVIMIENTOS DE INVENTARIO
        print("\n" + "-" * 120)
        print("MOVIMIENTOS DE INVENTARIO (ultimos 20)")
        print("-" * 120)

        movimientos = (
            MovimientoInventario.query.filter_by(producto_id=prod.id)
            .order_by(MovimientoInventario.fecha.desc())
            .limit(20)
            .all()
        )

        if movimientos:
            for mov in movimientos:
                print(f"  {mov.fecha}: {mov.tipo} ({mov.cantidad:+.0f})")
                print(f"    - Tipo: {mov.tipo}")
                print(f"    - Referencia: {mov.referencia_tipo} #{mov.referencia_id}")
                if mov.observaciones:
                    print(f"    - Observaciones: {mov.observaciones}")
        else:
            print("  Sin movimientos registrados")

        # CALCULO
        print("\n" + "=" * 120)
        print("ANALISIS Y CALCULO")
        print("=" * 120)

        stock_calculado = total_oc - total_req_entregado

        print(f"\nFORMULA: (Total OC) - (Total Requisiciones Entregadas)")
        print(f"CALCULO: {total_oc} - {total_req_entregado} = {stock_calculado}")
        print(f"\nStock en BD: {prod.stock_actual}")
        print(f"Stock Calculado: {stock_calculado}")
        print(f"DISCREPANCIA: {prod.stock_actual - stock_calculado:+.0f} unidades")

        print(f"\n\nSITUACION ACTUAL:")
        print(f"  Inventario Fisico (reportado por usuario): 42 unidades")
        print(f"  Inventario en BD: {prod.stock_actual} unidades")
        print(f"  DIFERENCIA: {42 - prod.stock_actual} unidades")

        print(
            f"\nREQUISICIONES PENDIENTES DE ENTREGAR: {total_req_solicitado - total_req_entregado} unidades"
        )

        try:
            if (42 - total_req_entregado) < 0:
                print(
                    f"\n  ADVERTENCIA: Si se entregan todas las requisiciones, el stock sería NEGATIVO"
                )
                print(
                    f"    Stock fisico (42) - Requisiciones por entregar ({total_req_solicitado - total_req_entregado}) = {42 - (total_req_solicitado - total_req_entregado)}"
                )
        except Exception as e:
            print(f"\nError en análisis final: {e}")


if __name__ == "__main__":
    try:
        diagnosticar_prod_047()
    except Exception as e:
        print(f"Error: {e}")
