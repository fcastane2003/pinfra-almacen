#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
APLICAR CORRECCION DE OC-INICIAL USANDO FORMULA INVERSA

OC-INICIAL = Stock Actual + Requisiciones Entregadas - Otras OC

Este script actualiza todos los OC-INICIAL en la BD sin tocar otras OC ni requisiciones
"""

import sqlite3
import os
from datetime import datetime

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 130)
print("APLICANDO CORRECCION DE OC-INICIAL")
print("=" * 130)
print("\nFormula: OC-INICIAL = Stock Actual + Requisiciones Entregadas - Otras OC\n")

# Obtener OC-INICIAL maestra
cursor.execute("SELECT id FROM ordenes_compra WHERE numero = 'OC-INICIAL' LIMIT 1")
oc_inicial_row = cursor.fetchone()

if not oc_inicial_row:
    print("[ERROR] No existe OC-INICIAL en la BD")
    conn.close()
    exit(1)

oc_inicial_id = oc_inicial_row["id"]

# Obtener todos los productos activos
cursor.execute(
    """
    SELECT p.id, p.sku, p.nombre, p.stock_actual
    FROM productos p
    WHERE p.activo = 1
    ORDER BY p.sku
"""
)

productos = cursor.fetchall()

print(
    f"{'SKU':<15} {'Nombre':<40} {'OC-INI Actual':<15} {'OC-INI Correcta':<15} {'Cambio':<10} {'Estado':<8}"
)
print("-" * 130)

total_actualizados = 0

for prod in productos:
    # Otras OC (después de 01/01/2025)
    cursor.execute(
        """
        SELECT COALESCE(SUM(ocd.cantidad), 0) as total
        FROM ordenes_compra_detalle ocd
        JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id
        WHERE oc.numero != 'OC-INICIAL' AND ocd.producto_id = ?
    """,
        (prod["id"],),
    )

    otras_oc = cursor.fetchone()["total"]

    # Requisiciones entregadas
    cursor.execute(
        """
        SELECT COALESCE(SUM(rd.cantidad_entregada), 0) as total
        FROM requisiciones_detalle rd
        WHERE rd.producto_id = ?
    """,
        (prod["id"],),
    )

    requisiciones = cursor.fetchone()["total"]

    # OC-INICIAL actual
    cursor.execute(
        """
        SELECT ocd.id, ocd.cantidad, ocd.costo_unitario
        FROM ordenes_compra_detalle ocd
        WHERE ocd.orden_compra_id = ? AND ocd.producto_id = ?
    """,
        (oc_inicial_id, prod["id"]),
    )

    oc_detalle = cursor.fetchone()

    # Calcular OC-INICIAL correcta
    oc_inicial_correcta = prod["stock_actual"] + requisiciones - otras_oc

    if oc_detalle:
        # Ya existe detalle, actualizar
        oc_inicial_actual = oc_detalle["cantidad"]

        if abs(oc_inicial_correcta - oc_inicial_actual) > 0.01:
            # Actualizar cantidad en detalle
            cursor.execute(
                """
                UPDATE ordenes_compra_detalle
                SET cantidad = ?, actualizado_en = ?
                WHERE id = ?
            """,
                (oc_inicial_correcta, datetime.now(), oc_detalle["id"]),
            )

            conn.commit()

            cambio = oc_inicial_correcta - oc_inicial_actual
            estado = "OK"
            total_actualizados += 1

            print(
                f"{prod['sku']:<15} {prod['nombre'][:40]:<40} {oc_inicial_actual:<15.0f} {oc_inicial_correcta:<15.0f} {cambio:<10.0f} {estado:<8}"
            )
    else:
        # No existe detalle, crear uno
        costo_unitario = 1.0  # Default

        cursor.execute(
            """
            INSERT INTO ordenes_compra_detalle 
            (orden_compra_id, producto_id, cantidad, costo_unitario, creado_en, actualizado_en)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (
                oc_inicial_id,
                prod["id"],
                oc_inicial_correcta,
                costo_unitario,
                datetime.now(),
                datetime.now(),
            ),
        )

        conn.commit()

        estado = "NUEVO"
        total_actualizados += 1

        print(
            f"{prod['sku']:<15} {prod['nombre'][:40]:<40} {'0':<15} {oc_inicial_correcta:<15.0f} {oc_inicial_correcta:<10.0f} {estado:<8}"
        )

# Recalcular total de OC-INICIAL
cursor.execute(
    """
    SELECT COALESCE(SUM(ocd.cantidad * ocd.costo_unitario), 0) as total
    FROM ordenes_compra_detalle ocd
    WHERE ocd.orden_compra_id = ?
""",
    (oc_inicial_id,),
)

nuevo_total_oc = cursor.fetchone()["total"]

cursor.execute(
    """
    UPDATE ordenes_compra
    SET total = ?, actualizado_en = ?
    WHERE id = ?
""",
    (nuevo_total_oc, datetime.now(), oc_inicial_id),
)

conn.commit()

print("\n" + "=" * 130)
print(f"ACTUALIZADOS: {total_actualizados} productos")
print(f"Total OC-INICIAL actualizado a: ${nuevo_total_oc:,.2f}")
print("=" * 130)

# VERIFICACION FINAL
print("\n[VERIFICACION FINAL]")
print("-" * 130)

cursor.execute(
    """
    SELECT 
        p.sku, p.nombre, p.stock_actual,
        COALESCE(SUM(CASE WHEN oc.numero = 'OC-INICIAL' THEN ocd.cantidad ELSE 0 END), 0) as oc_inicial,
        COALESCE((
            SELECT SUM(ocd.cantidad) 
            FROM ordenes_compra_detalle ocd
            JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id
            WHERE oc.numero != 'OC-INICIAL' AND ocd.producto_id = p.id
        ), 0) as otras_oc,
        COALESCE((
            SELECT SUM(rd.cantidad_entregada) 
            FROM requisiciones_detalle rd 
            WHERE rd.producto_id = p.id
        ), 0) as requisiciones
    FROM productos p
    LEFT JOIN ordenes_compra oc ON oc.numero = 'OC-INICIAL'
    LEFT JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id AND ocd.producto_id = p.id
    WHERE p.activo = 1
    GROUP BY p.id, p.sku, p.nombre, p.stock_actual
    ORDER BY p.sku
"""
)

todos_productos = cursor.fetchall()

print(
    f"{'SKU':<15} {'Stock BD':<12} {'OC-INI':<10} {'Otras OC':<10} {'Req.Ent':<10} {'Calculado':<12} {'Coincide':<10}"
)
print("-" * 130)

correctos = 0
incorrectos = 0

for prod in todos_productos:
    stock_calculado = prod["oc_inicial"] + prod["otras_oc"] - prod["requisiciones"]
    coincide = "OK" if abs(stock_calculado - prod["stock_actual"]) < 0.01 else "ERROR"

    if coincide == "OK":
        correctos += 1
    else:
        incorrectos += 1

    print(
        f"{prod['sku']:<15} {prod['stock_actual']:<12.0f} {prod['oc_inicial']:<10.0f} {prod['otras_oc']:<10.0f} {prod['requisiciones']:<10.0f} {stock_calculado:<12.0f} {coincide:<10}"
    )

print("\n" + "=" * 130)
print(
    f"RESULTADO: {correctos}/{len(todos_productos)} productos verificados correctamente"
)

if incorrectos == 0:
    print("\n[OK] CORRECCION COMPLETADA EXITOSAMENTE - TODOS LOS PRODUCTOS BALANCEADOS")
else:
    print(f"\n[ALERTA] {incorrectos} productos aun tienen discrepancias")

print("=" * 130)

conn.close()
