#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para procesar las 29 requisiciones PENDIENTES de PROD-047
- Marca entregas de las requisiciones pendientes
- Descuenta del stock aunque sea negativo
- Muestra resultado final con todas las cifras
"""

import sys
import os
import logging

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

logging.disable(logging.CRITICAL)
os.environ["FLASK_ENV"] = "production"

from app import create_app, db
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.inventario import Producto, MovimientoInventario


def procesar_pendientes():
    app = create_app()
    app.logger.disabled = True

    with app.app_context():
        print("\n" + "=" * 130)
        print("PROCESAR 29 REQUISICIONES PENDIENTES DE PROD-047")
        print("=" * 130)

        prod = Producto.query.filter_by(sku="PROD-047").first()

        if not prod:
            print("\nERROR: PROD-047 NO ENCONTRADO")
            return

        print(f"\nPRODUCTO: {prod.sku} - {prod.nombre}")
        print(f"Stock Actual ANTES: {prod.stock_actual}")

        # Buscar requisiciones PENDIENTES
        pendientes = (
            Requisicion.query.filter_by(estado="Pendiente")
            .join(RequisicionDetalle)
            .filter(RequisicionDetalle.producto_id == prod.id)
            .all()
        )

        # Eliminar duplicados
        pendientes = list(set(pendientes))

        print(f"\nRequisiciones PENDIENTES encontradas: {len(pendientes)}")

        total_pendiente = 0
        requisiciones_procesadas = []

        for idx, req in enumerate(pendientes, 1):
            # Obtener el detalle para este producto
            detalle = RequisicionDetalle.query.filter_by(
                requisicion_id=req.id, producto_id=prod.id
            ).first()

            if detalle:
                cantidad_solicitada = float(detalle.cantidad_solicitada or 0)
                cantidad_actual_entregada = float(detalle.cantidad_entregada or 0)

                # Si no tiene entrega registrada, usa la cantidad solicitada
                if cantidad_actual_entregada == 0:
                    cantidad_a_descontar = cantidad_solicitada
                else:
                    cantidad_a_descontar = (
                        cantidad_solicitada - cantidad_actual_entregada
                    )

                total_pendiente += cantidad_a_descontar

                if idx <= 10 or cantidad_a_descontar > 0:
                    print(
                        f"  {idx}. REQ #{req.numero}: {cantidad_a_descontar} unidades ({cantidad_solicitada} solicitadas)"
                    )

                # Marcar como entregado
                detalle.cantidad_entregada = cantidad_solicitada
                requisiciones_procesadas.append(req.numero)

        if len(pendientes) > 10:
            print(f"  ... y {len(pendientes) - 10} requisiciones más")

        db.session.commit()

        print(f"\nTotal unidades a descontar: {total_pendiente}")
        print(f"Requisiciones procesadas: {len(requisiciones_procesadas)}")

        # Calcular nuevo stock
        stock_nuevo = float(prod.stock_actual) - total_pendiente

        print(
            f"\nActualizando stock: {prod.stock_actual} - {total_pendiente} = {stock_nuevo}"
        )

        prod.stock_actual = stock_nuevo
        db.session.commit()

        print(f"[OK] Stock actualizado a: {prod.stock_actual}")

        # ========================================================================
        # REVISION FINAL DE CIFRAS
        # ========================================================================
        print("\n" + "=" * 130)
        print("REVISION FINAL DE CIFRAS - PROD-047")
        print("=" * 130)

        # Inventario Inicial
        mov_inicial = MovimientoInventario.query.filter_by(
            producto_id=prod.id, referencia_tipo="INVENTARIO_INICIAL"
        ).first()
        inventario_inicial = float(mov_inicial.cantidad) if mov_inicial else 0

        # Órdenes de Compra
        from src.models.compras import OrdenCompraDetalle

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

        # Cálculo esperado
        stock_esperado = inventario_inicial + ordenes_total - requisiciones_entregadas

        print(f"\nCIFRAS DEL SISTEMA:")
        print(f"  + Inventario Inicial: {inventario_inicial} unidades")
        print(f"  + Órdenes de Compra: {ordenes_total} unidades")
        print(
            f"  - Requisiciones Entregadas: {requisiciones_entregadas} unidades ({total_requisiciones} requisiciones)"
        )
        print(f"  = Stock Esperado: {stock_esperado} unidades")
        print(f"\nStock Actual en BD: {prod.stock_actual} unidades")
        print(f"Tu Inventario Físico: 42 unidades")

        print(f"\nDISCREPANCIAS:")
        print(f"  Sistema vs Físico: {prod.stock_actual - 42} unidades")
        print(f"  Esperado vs Físico: {stock_esperado - 42} unidades")

        # Resumen
        print("\n" + "=" * 130)
        print("RESUMEN")
        print("=" * 130)
        print(f"\nPRODUCTO: {prod.sku} - {prod.nombre}")
        print(f"\n✓ Inventario Inicial: {inventario_inicial} unidades")
        print(f"✓ Órdenes de Compra: {ordenes_total} unidades")
        print(
            f"✓ Requisiciones Entregadas: {requisiciones_entregadas} unidades en {total_requisiciones} requisiciones"
        )
        print(f"✓ Stock en BD: {prod.stock_actual} unidades")
        print(f"✓ Inventario Físico: 42 unidades")
        print(f"\nGap Físico vs Sistema: {abs(prod.stock_actual - 42)} unidades")

        print("\n" + "=" * 130)


if __name__ == "__main__":
    procesar_pendientes()
