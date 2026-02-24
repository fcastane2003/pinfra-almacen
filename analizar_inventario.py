#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para analizar PROD-002 y buscar las 2 botellas adicionales
"""

import sqlite3
import os
import sys

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 80)
print("BÚSQUEDA DE INVENTARIO PROD-002")
print("=" * 80)

# Primero obtener el ID de PROD-002
cursor.execute("SELECT id, sku, nombre FROM productos WHERE sku = 'PROD-002'")
producto = cursor.fetchone()

if not producto:
    print("❌ Producto PROD-002 no encontrado")
    # Buscar qué SKUs existen
    print("\nProductos disponibles:")
    cursor.execute("SELECT DISTINCT sku, nombre FROM productos LIMIT 10")
    for p in cursor.fetchall():
        print(f"  - {p['sku']}: {p['nombre']}")
    conn.close()
    sys.exit(1)

prod_id = producto["id"]
print(
    f"\n✓ Producto encontrado: {producto['sku']} - {producto['nombre']} (ID: {prod_id})"
)

# 1. TODAS LAS ÓRDENES DE COMPRA PARA PROD-002
print("\n1. ÓRDENES DE COMPRA")
print("-" * 80)
cursor.execute(
    """
    SELECT 
        oc.numero,
        oc.estado,
        oc.fecha_creacion,
        ocd.cantidad,
        ocd.costo_unitario
    FROM ordenes_compra oc
    JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
    WHERE ocd.producto_id = ?
    ORDER BY oc.fecha_creacion, oc.numero
""",
    (prod_id,),
)

ordenes = cursor.fetchall()
total_ordenado = 0

if not ordenes:
    print("❌ No se encontraron órdenes para PROD-002")
else:
    print(
        f"{'Orden':<15} {'Cantidad':<12} {'Costo Unit':<12} {'Estado':<15} {'Fecha':<12}"
    )
    print("-" * 80)

    for orden in ordenes:
        print(
            f"{orden['numero']:<15} {orden['cantidad']:<12.0f} {orden['costo_unitario']:<12.2f} "
            f"{orden['estado']:<15} {orden['fecha_creacion'][:10]}"
        )
        total_ordenado += orden["cantidad"]

    print("-" * 80)
    print(f"{'TOTAL':<15} {total_ordenado:<12.0f}")

# 2. TODAS LAS REQUISICIONES PARA PROD-002
print("\n2. REQUISICIONES")
print("-" * 80)
cursor.execute(
    """
    SELECT 
        r.numero,
        r.estado,
        r.fecha_solicitud,
        rd.cantidad_solicitada,
        rd.cantidad_entregada
    FROM requisiciones r
    JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
    WHERE rd.producto_id = ?
    ORDER BY r.fecha_solicitud, r.numero
""",
    (prod_id,),
)

requisiciones = cursor.fetchall()
total_solicitado = 0
total_entregado = 0

if not requisiciones:
    print("❌ No se encontraron requisiciones para PROD-002")
else:
    print(
        f"{'Requisición':<15} {'Solicitado':<12} {'Entregado':<12} {'Estado':<15} {'Fecha':<12}"
    )
    print("-" * 80)

    for req in requisiciones:
        fecha_str = req["fecha_solicitud"][:10] if req["fecha_solicitud"] else ""
        print(
            f"{req['numero']:<15} {req['cantidad_solicitada']:<12.0f} "
            f"{req['cantidad_entregada']:<12.0f} {req['estado']:<15} {fecha_str:<12}"
        )
        total_solicitado += req["cantidad_solicitada"]
        total_entregado += req["cantidad_entregada"]

    print("-" * 80)
    print(f"{'TOTAL':<15} {total_solicitado:<12.0f} {total_entregado:<12.0f}")

# 3. INVENTARIO ACTUAL
print("\n3. INVENTARIO ACTUAL")
print("-" * 80)
cursor.execute(
    """
    SELECT stock_actual, stock_minimo, stock_maximo
    FROM productos
    WHERE id = ?
""",
    (prod_id,),
)

stock_row = cursor.fetchone()
stock_actual = stock_row["stock_actual"] if stock_row else 0

print(f"Stock Actual: {stock_actual:.0f} unidades")
print(f"Stock Mínimo: {stock_row['stock_minimo']:.0f} unidades")
print(f"Stock Máximo: {stock_row['stock_maximo']:.0f} unidades")

# 4. ANÁLISIS
print("\n4. ANÁLISIS DEL FLUJO")
print("-" * 80)

print(f"Órdenes Recibidas (Total Ordenado): {total_ordenado:.0f} unidades")
print(f"Requisiciones Entregadas:           {total_entregado:.0f} unidades")
print(f"Inventario Actual:                  {stock_actual:.0f} unidades")
print()

esperado = total_ordenado - total_entregado
print(
    f"Balance Esperado: {total_ordenado:.0f} - {total_entregado:.0f} = {esperado:.0f}"
)
print(f"Stock Real:       {stock_actual:.0f}")
print()

if stock_actual == esperado:
    print("✓ BALANCE CORRECTO")
elif stock_actual > esperado:
    extra = stock_actual - esperado
    print(f"⚠️  EXTRA en inventario: {extra:.0f} unidades")
else:
    falta = esperado - stock_actual
    print(f"❌ FALTAN en inventario: {falta:.0f} unidades")

# 5. ANÁLISIS DETALLADO POR ORDEN
print("\n5. DETALLE POR ORDEN DE COMPRA")
print("-" * 80)

cursor.execute(
    """
    SELECT 
        oc.numero,
        oc.estado,
        SUM(ocd.cantidad) as cantidad_total
    FROM ordenes_compra oc
    JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
    WHERE ocd.producto_id = ?
    GROUP BY oc.id, oc.numero, oc.estado
    ORDER BY oc.numero
""",
    (prod_id,),
)

for row in cursor.fetchall():
    print(
        f"  {row['numero']}: {row['cantidad_total']:.0f} unidades - Estado: {row['estado']}"
    )

conn.close()
