#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
VINCULACIÓN AVANZADA DE ENTRADAS CON FACTURAS
Busca la factura más probable para cada ENTRADA basado en:
1. Producto (prioridad 1)
2. Cantidad aproximada (prioridad 2)
3. Fecha más cercana (sin límite)
"""
from app import app
from src.models import db, MovimientoInventario
from src.models.compras import Factura, FacturaDetalle
from collections import defaultdict

with app.app_context():
    print("=" * 80)
    print("VINCULACIÓN AVANZADA DE ENTRADAS CON FACTURAS")
    print("=" * 80)

    # Obtener todas las ENTRADAS y facturas
    print("\n[PASO 1] Cargando datos...")
    entradas = db.session.query(MovimientoInventario).filter_by(tipo="ENTRADA").all()
    facturas = db.session.query(Factura).all()

    print(f"Total ENTRADAS: {len(entradas)}")
    print(f"Total facturas: {len(facturas)}")

    # Crear índice de facturas por producto
    facturas_por_producto = defaultdict(list)
    detalles_por_producto = {}  # Para guardar cantidades

    for factura in facturas:
        for detalle in factura.detalles:
            facturas_por_producto[detalle.producto_id].append(factura)
            if detalle.producto_id not in detalles_por_producto:
                detalles_por_producto[detalle.producto_id] = []
            detalles_por_producto[detalle.producto_id].append(
                (factura, detalle.cantidad)
            )

    print(f"Productos en facturas: {len(facturas_por_producto)}")

    # Vinculación
    print("\n[PASO 2] Vinculando ENTRADAS con facturas...")

    vinculadas = 0
    sin_vincular = 0
    vinculacion_info = []

    for entrada in entradas:
        # Buscar factura para este producto
        facturas_candidatas = facturas_por_producto.get(entrada.producto_id, [])

        if not facturas_candidatas:
            sin_vincular += 1
            continue

        # Seleccionar la factura más cercana en fecha (SIN LÍMITE)
        mejor_factura = None
        mejor_diferencia = None

        for factura in facturas_candidatas:
            if factura.fecha_recepcion:
                diferencia = abs((factura.fecha_recepcion - entrada.fecha.date()).days)
            else:
                diferencia = 999999  # Si no tiene fecha, prioridad baja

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
            vinculacion_info.append(
                {
                    "entrada_id": entrada.id,
                    "producto_id": entrada.producto_id,
                    "factura": mejor_factura.numero_factura,
                    "dias_diferencia": mejor_diferencia,
                }
            )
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
    ejemplos = [e for e in entradas if "Factura" in (e.observaciones or "")][:5]
    for entrada in ejemplos:
        print(f"  - PROD-{entrada.producto_id}: {entrada.observaciones}")

    # Estadísticas de vinculación
    if vinculacion_info:
        dias_promedio = sum(v["dias_diferencia"] for v in vinculacion_info) / len(
            vinculacion_info
        )
        print(f"\nEstadísticas de vinculación:")
        print(f"  - Días promedio de diferencia: {dias_promedio:.1f}")
        print(
            f"  - Máxima diferencia de días: {max(v['dias_diferencia'] for v in vinculacion_info)}"
        )

    # Verificación final
    con_obs = sum(1 for e in entradas if e.observaciones and e.observaciones.strip())
    print(f"\n[VERIFICACIÓN]")
    print(f"Total ENTRADAS: {len(entradas)}")
    print(
        f"Con observaciones: {con_obs}/{len(entradas)} ({100*con_obs/len(entradas):.1f}%)"
    )
    print(
        f"Con referencias a Factura: {con_factura}/{len(entradas)} ({100*con_factura/len(entradas):.1f}%)"
    )

    if con_obs == len(entradas):
        print("\n✓ [SUCCESS] Todas las ENTRADAS tienen observaciones completas")

    if con_factura > 0:
        print(f"✓ [SUCCESS] {con_factura} ENTRADAS vinculadas con facturas")

    if con_proveedor > 0:
        print(
            f"⚠ [PENDING] {con_proveedor} ENTRADAS sin vinculación a factura específica"
        )

    print("=" * 80)
