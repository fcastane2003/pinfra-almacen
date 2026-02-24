#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para corregir PROD-047:
1. Agregar las 60 unidades de inventario inicial faltantes
2. Verificar las 68 unidades entregadas en 62 requisiciones registradas
3. Recalcular el stock esperado
"""

import sys
import os
import logging
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

logging.disable(logging.CRITICAL)
os.environ["FLASK_ENV"] = "production"

from app import create_app, db
from src.models.inventario import Producto, MovimientoInventario
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.compras import OrdenCompra, OrdenCompraDetalle
from src.models.usuarios import Usuario


def corregir_prod_047():
    app = create_app()
    app.logger.disabled = True

    with app.app_context():
        print("\n" + "=" * 130)
        print("CORRECCION DE PROD-047 - Limpiador multiusos (fabuloso g)")
        print("=" * 130)

        # Obtener usuario admin para registro
        admin_user = Usuario.query.filter_by(username="admin").first()
        if not admin_user:
            print("\nERROR: Usuario admin no encontrado")
            return

        prod = Producto.query.filter_by(sku="PROD-047").first()

        if not prod:
            print("\nERROR: PROD-047 NO ENCONTRADO")
            return

        print(f"\nPRODUCTO: {prod.sku} - {prod.nombre}")
        print(f"Stock Actual en BD: {prod.stock_actual}")

        # ========================================================================
        # PASO 1: AGREGAR INVENTARIO INICIAL FALTANTE (60 unidades)
        # ========================================================================
        print("\n" + "=" * 130)
        print("PASO 1: AGREGAR INVENTARIO INICIAL FALTANTE")
        print("=" * 130)

        # Verificar si ya existe movimiento de inventario inicial
        mov_inicial = MovimientoInventario.query.filter_by(
            producto_id=prod.id, referencia_tipo="INVENTARIO_INICIAL"
        ).first()

        if mov_inicial:
            print(f"\n[INFO] Ya existe movimiento de inventario inicial:")
            print(f"  - Fecha: {mov_inicial.fecha}")
            print(f"  - Cantidad: {mov_inicial.cantidad}")

            # Actualizar a 60 unidades si es necesario
            cantidad_actual = float(mov_inicial.cantidad)
            if cantidad_actual < 60:
                diferencia = 60 - cantidad_actual
                print(
                    f"\n[ACCION] Actualizando inventario inicial de {cantidad_actual} a 60 unidades"
                )
                mov_inicial.cantidad = 60
                db.session.commit()
                print(
                    f"[OK] Inventario inicial actualizado. Diferencia agregada: +{diferencia}"
                )
        else:
            print(
                f"\n[ACCION] Creando movimiento de inventario inicial con 60 unidades"
            )
            mov_inicial = MovimientoInventario(
                producto_id=prod.id,
                usuario_id=admin_user.id,
                tipo="Entrada",
                cantidad=60,
                referencia_tipo="INVENTARIO_INICIAL",
                referencia_id=0,
                fecha=datetime(2025, 11, 1, 0, 0, 0),
                observaciones="Inventario Inicial Registrado - PROD-047",
            )
            db.session.add(mov_inicial)
            db.session.commit()
            print(f"[OK] Movimiento de inventario inicial creado")

        # ========================================================================
        # PASO 2: VERIFICAR REQUISICIONES ENTREGADAS (68 unidades)
        # ========================================================================
        print("\n" + "=" * 130)
        print("PASO 2: VERIFICAR REQUISICIONES ENTREGADAS (68 unidades en 62 req)")
        print("=" * 130)

        req_detalles = RequisicionDetalle.query.filter_by(producto_id=prod.id).all()
        total_req_entregado = 0

        print(f"\nTotal requisiciones del producto: {len(req_detalles)}\n")

        for idx, detalle in enumerate(req_detalles, 1):
            req = detalle.requisicion
            entregadas = float(detalle.cantidad_entregada)
            total_req_entregado += entregadas

            if idx <= 15 or (
                entregadas > 0 and idx <= 30
            ):  # Mostrar primeras 15 o las que tienen entregas
                print(f"  {idx}. REQ #{req.numero}: {entregadas} entregadas")

        if len(req_detalles) > 15:
            print(f"  ... y {len(req_detalles) - 15} requisiciones más")

        print(
            f"\n[VERIFICACION] TOTAL REQUISICIONES ENTREGADAS: {total_req_entregado} unidades"
        )
        if total_req_entregado == 68:
            print(f"[OK] Confirmado: 68 unidades entregadas en requisiciones")
        else:
            print(f"[ADVERTENCIA] Se esperaban 68, pero hay {total_req_entregado}")

        # ========================================================================
        # PASO 3: RECALCULAR STOCK ESPERADO
        # ========================================================================
        print("\n" + "=" * 130)
        print("PASO 3: CALCULO DEL STOCK ESPERADO")
        print("=" * 130)

        # Obtener totales
        oc_detalles = OrdenCompraDetalle.query.filter_by(producto_id=prod.id).all()
        total_oc = sum(float(d.cantidad) for d in oc_detalles)

        print(f"\nComponentes del calculo:")
        print(f"  + Inventario Inicial: 60 unidades")
        print(f"  + Ordenes de Compra: {total_oc} unidades")
        print(f"  - Requisiciones Entregadas: {total_req_entregado} unidades")
        print(f"  = Stock Esperado: {60 + total_oc - total_req_entregado} unidades")

        stock_esperado = 60 + total_oc - total_req_entregado
        stock_actual = float(prod.stock_actual)

        print(f"\nComparativa:")
        print(f"  Stock en BD: {stock_actual} unidades")
        print(f"  Stock Esperado: {stock_esperado} unidades")
        print(f"  Tu Inventario Fisico: 42 unidades")

        print(f"\nDISCREPANCIAS:")
        print(f"  BD vs Esperado: {stock_actual - stock_esperado:+.0f} unidades")
        print(f"  Fisico vs Esperado: {42 - stock_esperado:+.0f} unidades")
        print(f"  Fisico vs BD: {42 - stock_actual:+.0f} unidades")

        # ========================================================================
        # PASO 4: ACTUALIZAR STOCK EN BD
        # ========================================================================
        print("\n" + "=" * 130)
        print("PASO 4: ACTUALIZAR STOCK EN BD AL VALOR ESPERADO")
        print("=" * 130)

        print(
            f"\n[ACCION] Actualizando stock de {stock_actual} a {stock_esperado} unidades"
        )
        prod.stock_actual = stock_esperado
        db.session.commit()
        print(f"[OK] Stock actualizado en la base de datos")

        # ========================================================================
        # RESUMEN FINAL
        # ========================================================================
        print("\n" + "=" * 130)
        print("RESUMEN FINAL")
        print("=" * 130)

        print(f"\nPRODUCTO CORREGIDO: {prod.sku} - {prod.nombre}")
        print(f"\nEstado del sistema (despues de correcciones):")
        print(f"  - Inventario Inicial: 60 unidades")
        print(f"  - Ordenes de Compra: {total_oc} unidades")
        print(
            f"  - Requisiciones Entregadas: {total_req_entregado} unidades en {len(req_detalles)} requisiciones"
        )
        print(f"  - Stock en BD (actualizado): {stock_esperado} unidades")
        print(f"  - Tu Inventario Fisico: 42 unidades")

        diferencia_final = 42 - stock_esperado
        print(f"\nDiferencia Fisica vs Sistema: {diferencia_final:+.0f} unidades")

        if diferencia_final < 0:
            print(f"\n⚠️  FALTAN {abs(diferencia_final):.0f} unidades por contabilizar")
            print(f"   Posibles causas:")
            print(f"   - Movimientos no registrados (devoluciones, pérdidas, ajustes)")
            print(f"   - Requisiciones parciales no completadas")
        elif diferencia_final > 0:
            print(f"\n✓ SOBRAN {diferencia_final:.0f} unidades en el sistema")
        else:
            print(f"\n✓ Stock coincide perfectamente!")

        print(f"\n" + "=" * 130)


if __name__ == "__main__":
    try:
        corregir_prod_047()
    except Exception as e:
        print(f"Error: {e}")
        import traceback

        traceback.print_exc()
