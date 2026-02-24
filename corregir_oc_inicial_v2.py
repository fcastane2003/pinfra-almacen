#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Corregir OC-INICIAL negativas y crear OC-INICIAL para productos sin ella
Basado en el stock real fisico
"""

import sqlite3
import os
from datetime import datetime

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 100)
print("CORRECCION DE OC-INICIAL NEGATIVAS Y CREACION DE OC-INICIAL FALTANTES")
print("=" * 100)

# 1. Obtener todos los productos con OC-INICIAL negativa
print("\n1. PRODUCTOS CON OC-INICIAL NEGATIVA")
print("-" * 100)

cursor.execute(
    """
    SELECT 
        p.id, p.sku, p.nombre, p.stock_actual,
        oc.id as oc_id, ocd.id as detalle_id, ocd.cantidad
    FROM productos p
    LEFT JOIN ordenes_compra oc ON oc.numero = 'OC-INICIAL'
    LEFT JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id AND ocd.producto_id = p.id
    WHERE p.activo = 1 AND ocd.cantidad < 0
    ORDER BY p.sku
"""
)

negativos = cursor.fetchall()

if negativos:
    print(f"Encontrados: {len(negativos)} productos con OC-INICIAL negativa\n")
    for prod in negativos:
        print(
            f"  {prod['sku']:<15} {prod['nombre'][:40]:<40} | OC-INICIAL: {prod['cantidad']:<8.0f} > Stock Real: {prod['stock_actual']:.0f}"
        )

        # Corregir: actualizar OC-INICIAL a stock_actual
        nueva_cantidad = prod["stock_actual"]
        cursor.execute(
            """
            UPDATE ordenes_compra_detalle
            SET cantidad = ?, actualizado_en = ?
            WHERE id = ?
        """,
            (nueva_cantidad, datetime.now(), prod["detalle_id"]),
        )

        # Actualizar total de OC
        cursor.execute(
            "SELECT costo_unitario FROM ordenes_compra_detalle WHERE id = ?",
            (prod["detalle_id"],),
        )
        costo = cursor.fetchone()["costo_unitario"]

        cursor.execute(
            """
            SELECT total FROM ordenes_compra WHERE id = ?
        """,
            (prod["oc_id"],),
        )
        oc_total = cursor.fetchone()["total"]

        diferencia_costo = (nueva_cantidad - prod["cantidad"]) * costo
        nuevo_total = oc_total + diferencia_costo

        cursor.execute(
            """
            UPDATE ordenes_compra
            SET total = ?, actualizado_en = ?
            WHERE id = ?
        """,
            (nuevo_total, datetime.now(), prod["oc_id"]),
        )

        conn.commit()
        print(f"    [OK] Corregida: {prod['cantidad']:.0f} > {nueva_cantidad:.0f}")
else:
    print("[OK] No hay OC-INICIAL negativas")

# 2. Obtener productos sin OC-INICIAL
print("\n2. PRODUCTOS SIN OC-INICIAL")
print("-" * 100)

cursor.execute(
    """
    SELECT p.id, p.sku, p.nombre, p.stock_actual, p.costo_unitario
    FROM productos p
    WHERE p.activo = 1
    AND NOT EXISTS (
        SELECT 1 FROM ordenes_compra oc
        JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
        WHERE oc.numero = 'OC-INICIAL' AND ocd.producto_id = p.id
    )
    ORDER BY p.sku
"""
)

sin_oc = cursor.fetchall()

if sin_oc:
    print(f"Encontrados: {len(sin_oc)} productos sin OC-INICIAL\n")

    # Obtener o crear la OC-INICIAL maestra
    cursor.execute(
        """
        SELECT id FROM ordenes_compra WHERE numero = 'OC-INICIAL' LIMIT 1
    """
    )

    oc_inicial = cursor.fetchone()

    if not oc_inicial:
        print("[*] OC-INICIAL no existe. Creandola...")
        cursor.execute(
            """
            INSERT INTO ordenes_compra (numero, proveedor_id, fecha_creacion, estado, total, creado_por_id, creado_en, actualizado_en)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                "OC-INICIAL",
                1,
                "2025-01-01",
                "Completada",
                0,
                1,
                datetime.now(),
                datetime.now(),
            ),
        )

        conn.commit()
        oc_inicial_id = cursor.lastrowid
    else:
        oc_inicial_id = oc_inicial["id"]

    # Crear detalle para cada producto sin OC-INICIAL
    total_oc = 0
    for prod in sin_oc:
        cantidad = prod["stock_actual"]
        costo = prod["costo_unitario"] if prod["costo_unitario"] else 1.00
        costo_total = cantidad * costo
        total_oc += costo_total

        print(
            f"  {prod['sku']:<15} {prod['nombre'][:40]:<40} | Stock Real: {cantidad:.0f}"
        )

        cursor.execute(
            """
            INSERT INTO ordenes_compra_detalle (orden_compra_id, producto_id, cantidad, costo_unitario, creado_en, actualizado_en)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (
                oc_inicial_id,
                prod["id"],
                cantidad,
                costo,
                datetime.now(),
                datetime.now(),
            ),
        )

        conn.commit()
        print(f"    [OK] Creada con cantidad: {cantidad:.0f}")

    # Actualizar total de OC-INICIAL
    cursor.execute(
        """
        SELECT COALESCE(SUM(ocd.cantidad * ocd.costo_unitario), 0) as total
        FROM ordenes_compra_detalle ocd
        WHERE ocd.orden_compra_id = ?
    """,
        (oc_inicial_id,),
    )

    nuevo_total = cursor.fetchone()["total"]
    cursor.execute(
        """
        UPDATE ordenes_compra SET total = ?, actualizado_en = ? WHERE id = ?
    """,
        (nuevo_total, datetime.now(), oc_inicial_id),
    )

    conn.commit()
    print(f"\n  [OK] Total OC-INICIAL actualizado: {nuevo_total:.2f}")
else:
    print("[OK] Todos los productos tienen OC-INICIAL")

# 3. Verificacion final
print("\n3. VERIFICACION FINAL - Productos Corregidos")
print("-" * 100)

cursor.execute(
    """
    SELECT 
        p.sku, p.nombre, p.stock_actual,
        COALESCE(SUM(ocd.cantidad), 0) as total_oc,
        COALESCE((
            SELECT SUM(rd.cantidad_entregada) 
            FROM requisiciones_detalle rd 
            WHERE rd.producto_id = p.id
        ), 0) as total_entregado
    FROM productos p
    LEFT JOIN ordenes_compra oc ON oc.numero = 'OC-INICIAL'
    LEFT JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id AND ocd.producto_id = p.id
    WHERE p.activo = 1
    GROUP BY p.id, p.sku, p.nombre, p.stock_actual
    ORDER BY p.sku
"""
)

todos_productos = cursor.fetchall()

productos_correctos = 0
productos_incorrectos = 0
incorrectos_lista = []

for prod in todos_productos:
    balance_esperado = prod["total_oc"] - prod["total_entregado"]
    stock_real = prod["stock_actual"]

    if (
        abs(balance_esperado - stock_real) < 0.01
    ):  # Permitir pequenos errores de redondeo
        productos_correctos += 1
    else:
        productos_incorrectos += 1
        incorrectos_lista.append(
            {
                "sku": prod["sku"],
                "nombre": prod["nombre"],
                "balance": balance_esperado,
                "stock": stock_real,
                "diferencia": balance_esperado - stock_real,
            }
        )

if incorrectos_lista:
    print(f"{'SKU':<15} {'Balance Esperado':<20} {'Stock Real':<15} {'Diferencia':<15}")
    print("-" * 100)
    for prod in incorrectos_lista:
        print(
            f"{prod['sku']:<15} {prod['balance']:<20.2f} {prod['stock']:<15.2f} {prod['diferencia']:<15.2f}"
        )

print(f"\n{'RESUMEN':<80}")
print("-" * 100)
print(f"Productos con balance CORRECTO: {productos_correctos}")
print(f"Productos con balance INCORRECTO: {productos_incorrectos}")
print(f"Total de productos: {len(todos_productos)}")

if productos_incorrectos == 0:
    print("\n[OK] TODOS LOS PRODUCTOS ESTAN BALANCEADOS CORRECTAMENTE")
else:
    print(f"\n[ALERTA] {productos_incorrectos} productos aun tienen discrepancias")

conn.close()
