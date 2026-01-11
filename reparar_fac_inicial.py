#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Reparación de FAC-INICIAL: Cambiar estado a 'Completada' y procesar movimientos"""

from app import create_app
from src.models.compras import Factura, FacturaDetalle
from src.models.inventario import Producto, MovimientoInventario
from src.models import db
from decimal import Decimal

app = create_app()

with app.app_context():
    print("\n" + "=" * 120)
    print("REPARACION: FAC-INICIAL")
    print("=" * 120)

    # Obtener FAC-INICIAL
    fac_inicial = Factura.query.filter_by(numero_factura="FAC-INICIAL").first()

    if not fac_inicial:
        print("[ERROR] No se encontró FAC-INICIAL")
        exit(1)

    print(f"\nFactura: {fac_inicial.numero_factura}")
    print(f"Estado actual: {fac_inicial.estado}")
    print(f"Procesada Inventario: {fac_inicial.procesada_inventario}")
    print(f"Detalles: {len(fac_inicial.detalles)}")

    # Cambiar estado a Completada
    print("\n[PASO 1] Cambiar estado a 'Completada'...")
    fac_inicial.estado = "Completada"
    fac_inicial.procesada_inventario = False  # Para forzar el re-procesamiento

    # Marcar todos los detalles como "Recibido" si son None
    print("[PASO 2] Marcar detalles como 'Recibido'...")
    for i, detalle in enumerate(fac_inicial.detalles, 1):
        if detalle.estado is None or detalle.estado == "":
            detalle.estado = "Recibido"
        if i % 20 == 0:
            print(f"  ... procesados {i} detalles")

    # Guardar cambios
    print("[PASO 3] Guardando cambios a base de datos...")
    try:
        db.session.add(fac_inicial)
        db.session.commit()
        print("✓ Cambios guardados exitosamente")
    except Exception as e:
        print(f"[ERROR] al guardar: {e}")
        db.session.rollback()
        exit(1)

    # Procesar factura: crear movimientos de inventario
    print("\n[PASO 4] Procesando factura - creando movimientos de inventario...")

    movimientos_creados = 0
    for detalle in fac_inicial.detalles:
        try:
            cantidad = float(detalle.cantidad or 0)
            if cantidad <= 0:
                continue

            producto = Producto.query.get(detalle.producto_id)
            if not producto:
                print(f"[ADVERTENCIA] Producto {detalle.producto_id} no encontrado")
                continue

            # Actualizar stock del producto
            producto.stock_actual = float(producto.stock_actual or 0) + cantidad

            # Crear movimiento de inventario
            movimiento = MovimientoInventario(
                producto_id=detalle.producto_id,
                tipo="Entrada",
                cantidad=Decimal(str(cantidad)),
                costo_unitario=detalle.precio_unitario,
                referencia_tipo="factura",
                referencia_id=fac_inicial.id,
                observaciones="Inventario inicial - FAC-INICIAL",
            )
            db.session.add(movimiento)
            movimientos_creados += 1

        except Exception as e:
            print(f"[ERROR] procesando detalle {detalle.id}: {e}")
            continue

    # Marcar factura como procesada
    fac_inicial.procesada_inventario = True

    # Guardar todos los movimientos
    print(f"[PASO 5] Guardando {movimientos_creados} movimientos de inventario...")
    try:
        db.session.add(fac_inicial)
        db.session.commit()
        print(f"✓ {movimientos_creados} movimientos creados exitosamente")
    except Exception as e:
        print(f"[ERROR] al guardar movimientos: {e}")
        db.session.rollback()
        exit(1)

    print("\n" + "=" * 120)
    print("REPARACION COMPLETADA")
    print("=" * 120)
    print(f"\n✓ FAC-INICIAL procesada correctamente")
    print(f"✓ Estado: Completada")
    print(f"✓ Movimientos de inventario creados: {movimientos_creados}")
    print(f"\nAhora ejecuta: python audit_inventory_complete.py")
    print("para verificar que todos los productos tienen stock correcto\n")
