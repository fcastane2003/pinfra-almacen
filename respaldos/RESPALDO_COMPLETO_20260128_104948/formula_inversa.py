#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CALCULO AL REVES PARA DETERMINAR OC-INICIAL CORRECTA

Fórmula: OC-INICIAL = Stock Actual + Requisiciones Entregadas - Otras OC

Esto nos dice qué debería ser OC-INICIAL para que el inventario sea correcto
considerando todas las OC actuales.
"""

import sqlite3
import os
from datetime import datetime

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 130)
print("CALCULO DE OC-INICIAL CORRECTA (FORMULA INVERSA)")
print("=" * 130)
print("\nFórmula: OC-INICIAL = Stock Actual + Requisiciones Entregadas - Otras OC\n")
print("Ejemplo del usuario: 16 + 2 - 8 = 10")
print(
    "  Donde: Stock Actual=16, Requisiciones=2, Otras OC=8, OC-INICIAL resultado=10\n"
)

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
    f"{'SKU':<15} {'Nombre':<40} {'Stock Act':<12} {'Req.Ent':<10} {'Otras OC':<10} {'OC-INI Calc':<12} {'OC-INI Actual':<12} {'Diferencia':<12}"
)
print("-" * 130)

cambios_necesarios = []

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
        SELECT COALESCE(SUM(ocd.cantidad), 0) as total
        FROM ordenes_compra_detalle ocd
        JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id
        WHERE oc.numero = 'OC-INICIAL' AND ocd.producto_id = ?
    """,
        (prod["id"],),
    )

    oc_inicial_actual = cursor.fetchone()["total"]

    # Calcular OC-INICIAL correcta
    oc_inicial_correcta = prod["stock_actual"] + requisiciones - otras_oc

    diferencia = oc_inicial_correcta - oc_inicial_actual

    print(
        f"{prod['sku']:<15} {prod['nombre'][:40]:<40} {prod['stock_actual']:<12.0f} {requisiciones:<10.0f} {otras_oc:<10.0f} {oc_inicial_correcta:<12.0f} {oc_inicial_actual:<12.0f} {diferencia:<12.0f}"
    )

    if abs(diferencia) > 0.01:
        cambios_necesarios.append(
            {
                "sku": prod["sku"],
                "nombre": prod["nombre"],
                "id": prod["id"],
                "stock_actual": prod["stock_actual"],
                "requisiciones": requisiciones,
                "otras_oc": otras_oc,
                "oc_inicial_actual": oc_inicial_actual,
                "oc_inicial_correcta": oc_inicial_correcta,
                "diferencia": diferencia,
            }
        )

print("\n" + "=" * 130)
print(
    f"RESUMEN: {len(cambios_necesarios)}/{len(productos)} productos necesitan ajuste en OC-INICIAL"
)
print("=" * 130)

if cambios_necesarios:
    print("\n[PRODUCTOS CON DISCREPANCIAS]")
    print("-" * 130)

    # Agrupar por si necesita aumentar o disminuir
    aumentar = [p for p in cambios_necesarios if p["diferencia"] > 0]
    disminuir = [p for p in cambios_necesarios if p["diferencia"] < 0]

    if aumentar:
        print(f"\n{len(aumentar)} Productos que NECESITAN AUMENTAR OC-INICIAL:")
        print(
            f"{'SKU':<15} {'Nombre':<40} {'OC-INI Actual':<15} {'OC-INI Correcta':<15} {'Aumento':<15}"
        )
        print("-" * 130)
        for prod in sorted(aumentar, key=lambda x: x["diferencia"], reverse=True):
            print(
                f"{prod['sku']:<15} {prod['nombre'][:40]:<40} {prod['oc_inicial_actual']:<15.0f} {prod['oc_inicial_correcta']:<15.0f} {prod['diferencia']:<15.0f}"
            )

    if disminuir:
        print(f"\n{len(disminuir)} Productos que NECESITAN DISMINUIR OC-INICIAL:")
        print(
            f"{'SKU':<15} {'Nombre':<40} {'OC-INI Actual':<15} {'OC-INI Correcta':<15} {'Reducción':<15}"
        )
        print("-" * 130)
        for prod in sorted(disminuir, key=lambda x: x["diferencia"]):
            print(
                f"{prod['sku']:<15} {prod['nombre'][:40]:<40} {prod['oc_inicial_actual']:<15.0f} {prod['oc_inicial_correcta']:<15.0f} {abs(prod['diferencia']):<15.0f}"
            )

print("\n" + "=" * 130)
print("EXPLICACION:")
print("=" * 130)
print(
    """
Si el OC-INI Calculada es MAYOR que OC-INI Actual:
  → Se han recibido (o debería haber) más unidades de las que registra OC-INICIAL
  → Sugiere: OC adicionales no registradas en OC-INICIAL

Si el OC-INI Calculada es MENOR que OC-INI Actual:
  → OC-INICIAL registra más de lo que realmente se consumió
  → Sugiere: Registros duplicados o incorrectos en OC-INICIAL

La fórmula verifica la consistencia:
  Stock Actual = OC-INICIAL + Otras OC - Requisiciones
"""
)

conn.close()
