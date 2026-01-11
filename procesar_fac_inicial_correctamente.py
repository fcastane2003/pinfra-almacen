#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Procesar FAC-INICIAL correctamente: Actualizar stock y crear movimientos de inventario
"""

from app import create_app
from src.models.compras import Factura, FacturaDetalle
from src.models.inventario import Producto, MovimientoInventario
from src.models import db
from decimal import Decimal

app = create_app()

with app.app_context():
    print("\n" + "=" * 120)
    print("PROCESAMIENTO CORRECTO DE FAC-INICIAL")
    print("=" * 120)

    # Obtener FAC-INICIAL
    fac_inicial = Factura.query.filter_by(numero_factura="FAC-INICIAL").first()

    if not fac_inicial:
        print("[ERROR] FAC-INICIAL no encontrada")
        exit(1)

    print(f"\nFactura: {fac_inicial.numero_factura}")
    print(f"Estado: {fac_inicial.estado}")
    print(f"Total detalles: {len(fac_inicial.detalles)}")

    # Limpiar movimientos existentes para esta factura
    print("\n[PASO 1] Limpiando movimientos existentes...")
    existentes = MovimientoInventario.query.filter(
        MovimientoInventario.referencia_tipo == "factura",
        MovimientoInventario.referencia_id == fac_inicial.id,
    ).delete()
    print(f"  - {existentes} movimientos eliminados")
    db.session.commit()

    # Procesar cada detalle
    print("\n[PASO 2] Procesando detalles y actualizando stock...")
    procesados = 0
    errores = 0

    for i, detalle in enumerate(fac_inicial.detalles, 1):
        try:
            cantidad = float(detalle.cantidad or 0)
            if cantidad <= 0:
                continue

            # Obtener producto
            producto = Producto.query.get(detalle.producto_id)
            if not producto:
                print(f"  [ERROR] Producto {detalle.producto_id} no existe")
                errores += 1
                continue

            # Actualizar stock_actual del producto
            producto.stock_actual = float(producto.stock_actual or 0) + cantidad

            # Crear movimiento de inventario
            movimiento = MovimientoInventario(
                producto_id=detalle.producto_id,
                tipo="Entrada",
                cantidad=Decimal(str(cantidad)),
                costo_unitario=detalle.precio_unitario,
                referencia_tipo="factura",
                referencia_id=fac_inicial.id,
                usuario_id=1,  # Usuario Administrator                observaciones=f"Inventario inicial - {fac_inicial.numero_factura}",
            )
            db.session.add(movimiento)
            db.session.add(producto)

            procesados += 1
            if i % 20 == 0:
                print(f"  - Procesados {i} detalles...")

        except Exception as e:
            print(f"  [ERROR] Detalle {detalle.id}: {str(e)}")
            errores += 1
            continue

    # Marcar como procesada
    fac_inicial.procesada_inventario = True
    db.session.add(fac_inicial)

    # Guardar todos los cambios
    print(f"\n[PASO 3] Guardando {procesados} cambios a base de datos...")
    try:
        db.session.commit()
        print(f"  [OK] Base de datos actualizada correctamente")
    except Exception as e:
        print(f"  [ERROR] Error al guardar: {e}")
        db.session.rollback()
        exit(1)

    # Resumen
    print("\n" + "=" * 120)
    print("PROCESAMIENTO COMPLETADO")
    print("=" * 120)
    print(f"\nDetalles procesados: {procesados}")
    print(f"Errores: {errores}")
    print(f"\nProximo paso:")
    print("  1. Ejecutar: python audit_inventory_complete.py")
    print("  2. Comparar resultados con INVENTARIO_2025.pdf")
    print("  3. Investigar discrepancias restantes")
    print()
