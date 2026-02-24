#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para diagnosticar los problemas con PROD-076 y PROD-077
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from src.models.inventario import Producto, MovimientoInventario
from src.models.compras import OrdenCompra, OrdenCompraDetalle
from src.models.requisiciones import Requisicion, RequisicionDetalle

app = create_app()


def diagnosticar():
    with app.app_context():
        print("\n" + "=" * 100)
        print("DIAGNÓSTICO PROD-076 Y PROD-077")
        print("=" * 100)

        # Buscar PROD-076
        prod_076 = Producto.query.filter_by(codigo="PROD-076").first()
        prod_077 = Producto.query.filter_by(codigo="PROD-077").first()

        for prod, codigo in [(prod_076, "PROD-076"), (prod_077, "PROD-077")]:
            if not prod:
                print(f"\n❌ {codigo} NO ENCONTRADO")
                continue

            print(f"\n{codigo} - {prod.nombre}")
            print("-" * 100)
            print(f"Stock Actual: {prod.stock_actual}")
            print(f"Stock Mínimo: {prod.stock_minimo}")
            print(f"Stock Máximo: {prod.stock_maximo}")

            # Órdenes de Compra
            oc_detalles = OrdenCompraDetalle.query.filter_by(producto_id=prod.id).all()
            print(f"\nÓrdenes de Compra asociadas: {len(oc_detalles)}")
            total_oc = 0
            for detalle in oc_detalles:
                orden = detalle.orden_compra
                total_oc += detalle.cantidad
                print(
                    f"  • OC #{orden.numero}: {detalle.cantidad} unidades (Estado: {orden.estado})"
                )
            print(f"  TOTAL OC: {total_oc}")

            # Requisiciones
            req_detalles = RequisicionDetalle.query.filter_by(producto_id=prod.id).all()
            print(f"\nRequisiciones asociadas: {len(req_detalles)}")
            total_req = 0
            for detalle in req_detalles:
                requisicion = detalle.requisicion
                total_req += detalle.cantidad_solicitada
                print(
                    f"  • REQ #{requisicion.numero}: {detalle.cantidad_solicitada} unidades (Estado: {requisicion.estado})"
                )
            print(f"  TOTAL REQ: {total_req}")

            # Movimientos
            movimientos = (
                MovimientoInventario.query.filter_by(producto_id=prod.id)
                .order_by(MovimientoInventario.fecha.desc())
                .all()
            )
            print(f"\nMovimientos de inventario: {len(movimientos)}")
            for mov in movimientos[:10]:  # Últimos 10
                print(
                    f"  • {mov.fecha}: {mov.tipo} ({mov.cantidad:+d}) - {mov.descripcion}"
                )

            print(
                f"\nCálculo: {total_oc} (OC) - {total_req} (REQ) = {total_oc - total_req}"
            )
            print(f"Stock Actual registrado: {prod.stock_actual}")
            print(f"Discrepancia: {prod.stock_actual - (total_oc - total_req)}")


if __name__ == "__main__":
    diagnosticar()
