#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sincronizar stock_actual con el balance calculado (OC-INICIAL - Requisiciones Entregadas)
"""

import sqlite3
import os
from datetime import datetime

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 100)
print("SINCRONIZACION DE STOCK_ACTUAL CON BALANCE CALCULADO")
print("=" * 100)

# Obtener todos los productos
cursor.execute(
    """
    SELECT 
        p.id, p.sku, p.nombre, p.stock_actual,
        COALESCE(SUM(CASE WHEN oc.numero = 'OC-INICIAL' THEN ocd.cantidad ELSE 0 END), 0) as oc_inicial_total,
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

productos = cursor.fetchall()

actualizados = 0
sin_cambio = 0

print("\nACTUALIZANDO STOCK_ACTUAL:")
print("-" * 100)

for prod in productos:
    balance_calculado = prod["oc_inicial_total"] - prod["total_entregado"]
    stock_actual = prod["stock_actual"]

    if abs(balance_calculado - stock_actual) > 0.01:  # Hay discrepancia
        # Actualizar stock_actual al balance calculado
        cursor.execute(
            """
            UPDATE productos
            SET stock_actual = ?, actualizado_en = ?
            WHERE id = ?
        """,
            (balance_calculado, datetime.now(), prod["id"]),
        )

        conn.commit()

        print(
            f"{prod['sku']:<15} {balance_calculado:<12.0f} (era {stock_actual:<12.0f}) OK"
        )
        actualizados += 1
    else:
        sin_cambio += 1

print("\n" + "=" * 100)
print(f"RESUMEN: {actualizados} productos actualizados, {sin_cambio} sin cambio")
print("=" * 100)

# Verificacion final
print("\nVERIFICACION FINAL:")
print("-" * 100)

cursor.execute(
    """
    SELECT 
        p.sku, p.nombre, p.stock_actual,
        COALESCE(SUM(CASE WHEN oc.numero = 'OC-INICIAL' THEN ocd.cantidad ELSE 0 END), 0) as oc_inicial_total,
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

correctos = 0
incorrectos = 0
incorrectos_lista = []

for prod in todos_productos:
    balance_esperado = prod["oc_inicial_total"] - prod["total_entregado"]
    stock_real = prod["stock_actual"]

    if abs(balance_esperado - stock_real) < 0.01:
        correctos += 1
    else:
        incorrectos += 1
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
    print(f"\n[ALERTA] Productos aun incorrectos ({incorrectos}):")
    print(f"{'SKU':<15} {'Balance':<15} {'Stock':<15} {'Diferencia':<15}")
    print("-" * 60)
    for prod in incorrectos_lista[:10]:  # Mostrar primeros 10
        print(
            f"{prod['sku']:<15} {prod['balance']:<15.0f} {prod['stock']:<15.0f} {prod['diferencia']:<15.0f}"
        )

print(f"\n{'RESULTADO FINAL':<80}")
print("-" * 100)
print(f"Productos con balance CORRECTO: {correctos}/{len(todos_productos)}")
print(f"Productos con balance INCORRECTO: {incorrectos}/{len(todos_productos)}")

if incorrectos == 0:
    print("\n[OK] TODOS LOS PRODUCTOS ESTAN BALANCEADOS CORRECTAMENTE!!!")
else:
    print(f"\n[ALERTA] {incorrectos} productos aun tienen discrepancias")

conn.close()
