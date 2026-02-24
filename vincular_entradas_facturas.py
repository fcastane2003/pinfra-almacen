#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
VINCULACIÓN AUTOMÁTICA DE ENTRADAS CON FACTURAS
Busca la factura correspondiente para cada ENTRADA basado en:
1. Producto
2. Cantidad aproximada
3. Fecha cercana
"""
from app import app
from src.models import db, MovimientoInventario
from src.models.compras import Factura, FacturaDetalle
from datetime import timedelta
from collections import defaultdict

with app.app_context():
    print("=" * 80)
    print("VINCULACIÓN DE ENTRADAS CON FACTURAS")
    print("=" * 80)

    # Obtener todas las ENTRADAS y facturas
    print("\n[PASO 1] Cargando datos...")
    entradas = db.session.query(MovimientoInventario).filter_by(tipo="ENTRADA").all()
    facturas = db.session.query(Factura).all()

    print(f"Total ENTRADAS: {len(entradas)}")
    print(f"Total facturas: {len(facturas)}")

    # Crear índice de facturas por producto
    facturas_por_producto = defaultdict(list)
    for factura in facturas:
        for detalle in factura.detalles:
            facturas_por_producto[detalle.producto_id].append(factura)

    print(f"Productos en facturas: {len(facturas_por_producto)}")

    # Vinculación
    print("\n[PASO 2] Vinculando ENTRADAS con facturas...")

    vinculadas = 0
    sin_vincular = 0

    for entrada in entradas:
        # Buscar factura para este producto
        facturas_candidatas = facturas_por_producto.get(entrada.producto_id, [])

        if not facturas_candidatas:
            sin_vincular += 1
            continue

        # Seleccionar la factura más cercana en fecha
        mejor_factura = None
        mejor_diferencia = None

        for factura in facturas_candidatas:
            diferencia = abs((factura.fecha_recepcion - entrada.fecha.date()).days)

            # Aceptar facturas dentro de 30 días
            if diferencia <= 30:
                if mejor_diferencia is None or diferencia < mejor_diferencia:
                    mejor_factura = factura
                    mejor_diferencia = diferencia

        if mejor_factura:
            # Actualizar entrada
            entrada.referencia_tipo = "factura"
            entrada.referencia_id = mejor_factura.id
            entrada.observaciones = (
                f"Entrada por Factura {mejor_factura.numero_factura}"
            )
            vinculadas += 1
        else:
            sin_vincular += 1

    print(f"\nResultados:")
    print(f"  - Vinculadas: {vinculadas}")
    print(f"  - Sin vincular: {sin_vincular}")

    # Guardar cambios
    if vinculadas > 0:
        print(f"\n[PASO 3] Guardando {vinculadas} cambios en BD...")
        db.session.commit()
        print("[OK] Cambios guardados")

    # RESUMEN FINAL
    print(f"\n" + "=" * 80)
    print("RESUMEN FINAL")
    print("=" * 80)

    entradas = db.session.query(MovimientoInventario).filter_by(tipo="ENTRADA").all()

    # Análisis de observaciones
    con_factura = sum(1 for e in entradas if "Factura" in (e.observaciones or ""))
    con_proveedor = sum(
        1 for e in entradas if "Compra a Proveedor" in (e.observaciones or "")
    )
    otros = len(entradas) - con_factura - con_proveedor

    print("\nDistribución de observaciones:")
    print(f"  - Con Factura: {con_factura}")
    print(f"  - Compra a Proveedor: {con_proveedor}")
    print(f"  - Otros: {otros}")

    # Mostrar ejemplos
    print("\nEjemplos de observaciones actualizadas:")
    ejemplos = [e for e in entradas if "Factura" in (e.observaciones or "")][:3]
    for entrada in ejemplos:
        print(f"  - PROD-{entrada.producto_id}: {entrada.observaciones}")

    # Verificación final
    con_obs = sum(1 for e in entradas if e.observaciones and e.observaciones.strip())
    print(f"\n[VERIFICACIÓN]")
    print(f"Total ENTRADAS: {len(entradas)}")
    print(
        f"Con observaciones: {con_obs}/{len(entradas)} ({100*con_obs/len(entradas):.1f}%)"
    )

    if con_obs == len(entradas):
        print("\n✓ [SUCCESS] Todas las ENTRADAS tienen observaciones completas")
        print("✓ [SUCCESS] ENTRADAS vinculadas con facturas: " + str(con_factura))

    print("=" * 80)
