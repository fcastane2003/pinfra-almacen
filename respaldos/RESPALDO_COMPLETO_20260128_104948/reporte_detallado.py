#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REPORTE DETALLADO DE INVENTARIO
Muestra: OC-INICIAL + Otras OC - Requisiciones = Stock Real
"""

import sqlite3
import os
from datetime import datetime

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 180)
print("REPORTE DETALLADO DE INVENTARIO - ANALISIS POR PRODUCTO")
print("=" * 180)
print(f"\nFórmula: Stock Real = OC-INICIAL + Otras OC - Requisiciones Entregadas\n")
print(f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

# Obtener todos los productos
cursor.execute(
    """
    SELECT p.id, p.sku, p.nombre, p.stock_actual, p.costo_unitario
    FROM productos p
    WHERE p.activo = 1
    ORDER BY p.sku
"""
)

productos = cursor.fetchall()

# Crear archivo de salida
with open("reporte_detallado_inventario.txt", "w", encoding="utf-8") as f:
    f.write("=" * 180 + "\n")
    f.write("REPORTE DETALLADO DE INVENTARIO - ANALISIS POR PRODUCTO\n")
    f.write("=" * 180 + "\n")
    f.write(
        f"\nFórmula: Stock Real = OC-INICIAL + Otras OC - Requisiciones Entregadas\n\n"
    )
    f.write(f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

    # Header
    header = f"{'SKU':<15} {'Nombre':<40} {'OC-INI':<12} {'Otras OC':<12} {'Req.Ent':<12} {'Calculado':<12} {'Stock Real':<12} {'Diferencia':<12} {'Estado':<10}\n"
    separator = "-" * 180

    print(header)
    f.write(header)
    print(separator)
    f.write(separator + "\n")

    correctos = 0
    incorrectos = 0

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

        # Otras OC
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

        # Requisiciones
        cursor.execute(
            """
            SELECT COALESCE(SUM(rd.cantidad_entregada), 0) as total
            FROM requisiciones_detalle rd
            WHERE rd.producto_id = ?
        """,
            (prod["id"],),
        )
        requisiciones = cursor.fetchone()["total"]

        # Calculado
        calculado = oc_inicial + otras_oc - requisiciones
        stock_real = prod["stock_actual"]
        diferencia = stock_real - calculado

        # Estado
        if abs(diferencia) < 0.01:
            estado = "OK"
            correctos += 1
        else:
            estado = "ERROR"
            incorrectos += 1

        linea = f"{prod['sku']:<15} {prod['nombre'][:40]:<40} {oc_inicial:<12.0f} {otras_oc:<12.0f} {requisiciones:<12.0f} {calculado:<12.0f} {stock_real:<12.0f} {diferencia:<12.0f} {estado:<10}\n"
        print(linea, end="")
        f.write(linea)

    # Resumen
    print(separator)
    f.write(separator + "\n")
    print(
        f"\nRESUMEN: {correctos}/{len(productos)} productos correctos, {incorrectos} con errores"
    )
    f.write(
        f"\nRESUMEN: {correctos}/{len(productos)} productos correctos, {incorrectos} con errores\n"
    )

    # Totales
    cursor.execute(
        """
        SELECT 
            (SELECT COALESCE(SUM(ocd.cantidad), 0) FROM ordenes_compra_detalle ocd 
             JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id WHERE oc.numero = 'OC-INICIAL') as total_oc_inicial,
            (SELECT COALESCE(SUM(ocd.cantidad), 0) FROM ordenes_compra_detalle ocd 
             JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id WHERE oc.numero != 'OC-INICIAL') as total_otras_oc,
            (SELECT COALESCE(SUM(rd.cantidad_entregada), 0) FROM requisiciones_detalle rd) as total_requisiciones,
            (SELECT COALESCE(SUM(stock_actual), 0) FROM productos WHERE activo = 1) as total_stock
    """
    )

    totales = cursor.fetchone()

    f.write("\n" + "=" * 180 + "\n")
    f.write("TOTALES\n")
    f.write("=" * 180 + "\n")
    f.write(f"Total OC-INICIAL: {totales['total_oc_inicial']:.0f} unidades\n")
    f.write(f"Total Otras OC: {totales['total_otras_oc']:.0f} unidades\n")
    f.write(f"Total Requisiciones: {totales['total_requisiciones']:.0f} unidades\n")
    f.write(f"Total Stock Real: {totales['total_stock']:.0f} unidades\n")
    f.write(
        f"Calculado (OC-INI + Otras OC - Req): {totales['total_oc_inicial'] + totales['total_otras_oc'] - totales['total_requisiciones']:.0f} unidades\n"
    )

print(f"\n{'=' * 180}")
print("TOTALES")
print(f"{'=' * 180}")
print(f"Total OC-INICIAL: {totales['total_oc_inicial']:.0f} unidades")
print(f"Total Otras OC: {totales['total_otras_oc']:.0f} unidades")
print(f"Total Requisiciones: {totales['total_requisiciones']:.0f} unidades")
print(f"Total Stock Real: {totales['total_stock']:.0f} unidades")
print(
    f"Calculado: {totales['total_oc_inicial'] + totales['total_otras_oc'] - totales['total_requisiciones']:.0f} unidades"
)

print(f"\n[OK] Reporte guardado en: reporte_detallado_inventario.txt")

conn.close()
