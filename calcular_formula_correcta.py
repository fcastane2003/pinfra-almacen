#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
INVENTARIO CORRECTAMENTE CALCULADO CON LA FORMULA:

Stock Actual = OC-INICIAL + Otras OC - Requisiciones Entregadas

O al revés para calcular el OC-INICIAL ajustado:

OC-INICIAL = Stock Actual + Requisiciones Entregadas - Otras OC
"""

import sqlite3
import os
from datetime import datetime

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 120)
print("INVENTARIO - FORMULA CORRECTA")
print("=" * 120)
print("\nFOrmula: Stock Actual = OC-INICIAL + Otras OC - Requisiciones Entregadas\n")

# Obtener todos los productos activos
cursor.execute(
    """
    SELECT p.id, p.sku, p.nombre, p.stock_actual, p.costo_unitario
    FROM productos p
    WHERE p.activo = 1
    ORDER BY p.sku
"""
)

productos = cursor.fetchall()

print(
    f"{'SKU':<15} {'Nombre':<40} {'OC-INI':<10} {'Otras OC':<10} {'Req.Ent':<10} {'Stock Calc':<12} {'Stock BD':<10} {'Diferencia':<10}"
)
print("-" * 120)

ajustes_necesarios = []

for prod in productos:
    # OC-INICIAL
    cursor.execute(
        """
        SELECT COALESCE(SUM(ocd.cantidad), 0) as total
        FROM ordenes_compra_detalle ocd
        JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id
        WHERE oc.numero = 'OC-INICIAL' AND ocd.producto_id = ?
    """,
        (prod["id"],),
    )

    oc_inicial = cursor.fetchone()["total"]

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

    # Stock calculado con fórmula completa
    stock_calculado = oc_inicial + otras_oc - requisiciones
    stock_bd = prod["stock_actual"]
    diferencia = stock_calculado - stock_bd

    print(
        f"{prod['sku']:<15} {prod['nombre'][:40]:<40} {oc_inicial:<10.0f} {otras_oc:<10.0f} {requisiciones:<10.0f} {stock_calculado:<12.0f} {stock_bd:<10.0f} {diferencia:<10.0f}"
    )

    if abs(diferencia) > 0.01:
        ajustes_necesarios.append(
            {
                "sku": prod["sku"],
                "nombre": prod["nombre"],
                "id": prod["id"],
                "oc_inicial": oc_inicial,
                "otras_oc": otras_oc,
                "requisiciones": requisiciones,
                "stock_bd": stock_bd,
                "stock_calculado": stock_calculado,
                "diferencia": diferencia,
                "oc_inicial_ajustada": stock_bd + requisiciones - otras_oc,
            }
        )

print("\n" + "=" * 120)
print(f"RESUMEN: {len(ajustes_necesarios)} productos necesitan ajuste en OC-INICIAL")
print("=" * 120)

if ajustes_necesarios:
    print("\nAJUSTES NECESARIOS EN OC-INICIAL:")
    print("-" * 120)
    print(
        f"{'SKU':<15} {'Nombre':<40} {'OC-INI Actual':<15} {'OC-INI Ajustada':<15} {'Diferencia':<15}"
    )
    print("-" * 120)

    for prod in ajustes_necesarios:
        ajuste = prod["oc_inicial_ajustada"] - prod["oc_inicial"]
        print(
            f"{prod['sku']:<15} {prod['nombre'][:40]:<40} {prod['oc_inicial']:<15.0f} {prod['oc_inicial_ajustada']:<15.0f} {ajuste:<15.0f}"
        )

conn.close()
