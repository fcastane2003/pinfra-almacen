#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analizar todos los productos y ajustar OC-INICIAL para que el stock real sea correcto
"""

import sqlite3
import os
from datetime import datetime

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 100)
print("ANÁLISIS COMPLETO DE TODOS LOS PRODUCTOS - AJUSTE DE INVENTARIO REAL")
print("=" * 100)

# Obtener todos los productos
cursor.execute(
    """
    SELECT id, sku, nombre, stock_actual
    FROM productos
    WHERE activo = 1
    ORDER BY sku
"""
)

productos = cursor.fetchall()

print(f"\nTotal de productos activos: {len(productos)}\n")

ajustes_realizados = []

for prod in productos:
    prod_id = prod["id"]
    sku = prod["sku"]
    nombre = prod["nombre"]
    stock_actual = prod["stock_actual"]

    # Obtener total de OCs (todas las órdenes)
    cursor.execute(
        """
        SELECT COALESCE(SUM(ocd.cantidad), 0) as total_oc
        FROM ordenes_compra oc
        JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
        WHERE ocd.producto_id = ?
    """,
        (prod_id,),
    )

    result_oc = cursor.fetchone()
    total_oc = result_oc["total_oc"] if result_oc else 0

    # Obtener total de requisiciones entregadas
    cursor.execute(
        """
        SELECT COALESCE(SUM(rd.cantidad_entregada), 0) as total_entregado
        FROM requisiciones r
        JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
        WHERE rd.producto_id = ?
    """,
        (prod_id,),
    )

    result_req = cursor.fetchone()
    total_entregado = result_req["total_entregado"] if result_req else 0

    # Calcular el balance esperado
    balance_esperado = total_oc - total_entregado

    # Calcular diferencia
    diferencia = stock_actual - balance_esperado

    # Solo mostrar y ajustar si hay diferencia
    if diferencia != 0:
        print(f"\n{'SKU':<15} {sku}")
        print(f"{'Nombre':<15} {nombre[:50]}")
        print(f"  OC Total:          {total_oc:.2f}")
        print(f"  Entregado:         {total_entregado:.2f}")
        print(f"  Balance Esperado:  {balance_esperado:.2f}")
        print(f"  Stock Actual:      {stock_actual:.2f}")
        print(f"  DIFERENCIA:        {diferencia:.2f} ← AJUSTE NECESARIO")

        # Obtener OC-INICIAL actual
        cursor.execute(
            """
            SELECT oc.id, ocd.id as detalle_id, ocd.cantidad, oc.total, ocd.costo_unitario
            FROM ordenes_compra oc
            JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
            WHERE oc.numero = 'OC-INICIAL' AND ocd.producto_id = ?
        """,
            (prod_id,),
        )

        oc_inicial = cursor.fetchone()

        if oc_inicial:
            cantidad_actual = oc_inicial["cantidad"]
            nueva_cantidad = cantidad_actual + diferencia

            # Actualizar OC-INICIAL
            cursor.execute(
                """
                UPDATE ordenes_compra_detalle
                SET cantidad = ?, actualizado_en = ?
                WHERE id = ?
            """,
                (nueva_cantidad, datetime.now(), oc_inicial["detalle_id"]),
            )

            # Actualizar total de OC
            nuevo_total = oc_inicial["costo_unitario"] * nueva_cantidad
            cursor.execute(
                """
                SELECT total FROM ordenes_compra WHERE id = ?
            """,
                (oc_inicial["id"],),
            )

            oc_total_actual = cursor.fetchone()["total"]
            incremento_costo = diferencia * oc_inicial["costo_unitario"]
            nuevo_total_oc = oc_total_actual + incremento_costo

            cursor.execute(
                """
                UPDATE ordenes_compra
                SET total = ?, actualizado_en = ?
                WHERE id = ?
            """,
                (nuevo_total_oc, datetime.now(), oc_inicial["id"]),
            )

            # Actualizar stock_actual del producto
            cursor.execute(
                """
                UPDATE productos
                SET stock_actual = ?, actualizado_en = ?
                WHERE id = ?
            """,
                (stock_actual, datetime.now(), prod_id),
            )

            conn.commit()

            print(
                f"  ✓ OC-INICIAL ajustada: {cantidad_actual:.2f} → {nueva_cantidad:.2f} unidades"
            )

            ajustes_realizados.append(
                {
                    "sku": sku,
                    "nombre": nombre[:30],
                    "cantidad_anterior": cantidad_actual,
                    "cantidad_nueva": nueva_cantidad,
                    "diferencia": diferencia,
                    "stock_real": stock_actual,
                }
            )
        else:
            print(f"  ⚠️  OC-INICIAL no existe para este producto")

# Resumen
print("\n" + "=" * 100)
print("RESUMEN DE AJUSTES REALIZADOS")
print("=" * 100)

if ajustes_realizados:
    print(f"\nTotal de productos ajustados: {len(ajustes_realizados)}\n")

    print(
        f"{'SKU':<15} {'Nombre':<30} {'Antes':<12} {'Después':<12} {'Diferencia':<12} {'Stock Real':<12}"
    )
    print("-" * 100)

    for ajuste in ajustes_realizados:
        print(
            f"{ajuste['sku']:<15} {ajuste['nombre']:<30} {ajuste['cantidad_anterior']:<12.2f} "
            f"{ajuste['cantidad_nueva']:<12.2f} {ajuste['diferencia']:<12.2f} {ajuste['stock_real']:<12.2f}"
        )

    print("\n✓ TODOS LOS AJUSTES COMPLETADOS")
else:
    print(
        "\n✓ No hay diferencias. Todos los productos están balanceados correctamente."
    )

conn.close()
