#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para verificar cifras DESPUÉS de marcar requisiciones como ENTREGADAS
- Cuenta requisiciones en estado ENTREGADA
- Suma unidades entregadas
- Recalcula stock esperado
- Compara con inventario físico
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
from src.models.compras import OrdenCompraDetalle


def verificar_cifras_finales():
    app = create_app()
    app.logger.disabled = True

    with app.app_context():
        print("\n" + "=" * 130)
        print("VERIFICACION FINAL DE CIFRAS - PROD-047")
        print("=" * 130)

        prod = Producto.query.filter_by(sku="PROD-047").first()

        if not prod:
            print("\nERROR: PROD-047 NO ENCONTRADO")
            return

        print(f"\nPRODUCTO: {prod.sku} - {prod.nombre}")

        # ========================================================================
        # LECTURA DE DATOS
        # ========================================================================
        print("\n" + "=" * 130)
        print("LECTURA DE DATOS DEL SISTEMA")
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

        # Requisiciones por estado
        req_entregadas = (
            Requisicion.query.filter_by(estado="Entregada")
            .join(RequisicionDetalle)
            .filter(RequisicionDetalle.producto_id == prod.id)
            .all()
        )
        req_entregadas = list(set(req_entregadas))

        req_pendientes = (
            Requisicion.query.filter_by(estado="Pendiente")
            .join(RequisicionDetalle)
            .filter(RequisicionDetalle.producto_id == prod.id)
            .all()
        )
        req_pendientes = list(set(req_pendientes))

        req_todas = (
            Requisicion.query.join(RequisicionDetalle)
            .filter(RequisicionDetalle.producto_id == prod.id)
            .all()
        )
        req_todas = list(set(req_todas))

        # Unidades entregadas
        req_detalles = RequisicionDetalle.query.filter_by(producto_id=prod.id).all()
        unidades_entregadas = sum(
            float(d.cantidad_entregada or 0) for d in req_detalles
        )

        # Stock
        stock_sistema = float(prod.stock_actual)
        stock_fisico = 42.0
        stock_esperado = inventario_inicial + ordenes_total - unidades_entregadas

        # ========================================================================
        # MOSTRAR RESULTADOS
        # ========================================================================
        print(f"\n1. INVENTARIO INICIAL:")
        print(f"   {inventario_inicial} unidades")

        print(f"\n2. ÓRDENES DE COMPRA:")
        print(f"   {ordenes_total} unidades")

        print(f"\n3. REQUISICIONES:")
        print(f"   Total requisiciones: {len(req_todas)}")
        print(f"   - Entregadas: {len(req_entregadas)}")
        print(f"   - Pendientes: {len(req_pendientes)}")

        print(f"\n4. UNIDADES ENTREGADAS:")
        print(f"   {unidades_entregadas} unidades")

        print(f"\n5. CALCULO:")
        print(
            f"   {inventario_inicial} + {ordenes_total} - {unidades_entregadas} = {stock_esperado}"
        )

        print(f"\n6. STOCK:")
        print(f"   Sistema: {stock_sistema} unidades")
        print(f"   Físico: {stock_fisico} unidades")
        print(f"   Esperado: {stock_esperado} unidades")

        # ========================================================================
        # VALIDACION
        # ========================================================================
        print("\n" + "=" * 130)
        print("VALIDACION")
        print("=" * 130)

        print(f"\n✓ Consistencia Sistema = Esperado: ", end="")
        if stock_sistema == stock_esperado:
            print(f"✅ SÍ ({stock_sistema} = {stock_esperado})")
        else:
            print(f"❌ NO ({stock_sistema} ≠ {stock_esperado})")

        print(
            f"✓ Discrepancia Físico vs Sistema: {abs(stock_sistema - stock_fisico)} unidades"
        )

        # ========================================================================
        # RESUMEN
        # ========================================================================
        print("\n" + "=" * 130)
        print("RESUMEN FINAL")
        print("=" * 130)

        print(f"\nPRODUCTO: PROD-047 - Limpiador multiusos (fabuloso g)")
        print(f"\n✓ Inventario Inicial: {inventario_inicial}")
        print(f"✓ Órdenes de Compra: {ordenes_total}")
        print(
            f"✓ Requisiciones Entregadas: {unidades_entregadas} en {len(req_entregadas)} requisiciones"
        )
        print(f"✓ Stock en BD: {stock_sistema}")
        print(f"✓ Stock Físico: {stock_fisico}")
        print(
            f"\nFórmula: {inventario_inicial} + {ordenes_total} - {unidades_entregadas} = {stock_esperado}"
        )

        if stock_sistema != stock_fisico:
            print(f"\n⚠️  Gap pendiente: {abs(stock_sistema - stock_fisico)} unidades")
            if stock_sistema > stock_fisico:
                print(
                    f"    Sistema tiene {stock_sistema - stock_fisico} unidades MÁS de lo físico"
                )
            else:
                print(
                    f"    Sistema tiene {stock_fisico - stock_sistema} unidades MENOS de lo físico"
                )

        print("\n" + "=" * 130)


if __name__ == "__main__":
    verificar_cifras_finales()
