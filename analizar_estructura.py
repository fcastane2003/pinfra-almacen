#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Análisis de estructura de BD para trazabilidad PEPS/FIFO
"""

import sqlite3

db = sqlite3.connect("instance/almacen_pinfra.db")
c = db.cursor()

print("\n" + "=" * 80)
print("ANÁLISIS DE ESTRUCTURA - DISEÑO TRAZABILIDAD PEPS/FIFO")
print("=" * 80 + "\n")

# 1. Tablas de requisiciones
print("[1] FLUJO DE SALIDA (REQUISICIONES):")
c.execute("PRAGMA table_info(requisiciones)")
print("    Columnas requisiciones:")
for col in c.fetchall()[:8]:
    print(f"      - {col[1]} ({col[2]})")

c.execute("SELECT COUNT(*) FROM requisiciones_detalle")
print(f"    → requisiciones_detalle: {c.fetchone()[0]} registros")

# 2. Tablas de entrada (Ordenes de Compra)
print("\n[2] FLUJO DE ENTRADA (ORDENES DE COMPRA):")
c.execute("PRAGMA table_info(ordenes_compra)")
print("    Columnas ordenes_compra:")
for col in c.fetchall()[:6]:
    print(f"      - {col[1]} ({col[2]})")

c.execute("SELECT COUNT(*) FROM ordenes_compra_detalle")
print(f"    → ordenes_compra_detalle: {c.fetchone()[0]} registros")

# 3. Facturas
print("\n[3] COMPROBANTES (FACTURAS):")
c.execute("SELECT COUNT(*) FROM facturas")
print(f"    → facturas: {c.fetchone()[0]} registros")

c.execute("SELECT COUNT(*) FROM facturas_detalle")
print(f"    → facturas_detalle: {c.fetchone()[0]} registros")

# 4. Lotes para PEPS/FIFO
print("\n[4] GESTIÓN DE LOTES (PEPS/FIFO):")
c.execute("SELECT COUNT(*) FROM lotes")
lotes = c.fetchone()[0]
print(f"    → lotes: {lotes} registros")

# Revisar estructura de lotes
c.execute("PRAGMA table_info(lotes)")
print("    Columnas lotes:")
for col in c.fetchall()[:8]:
    print(f"      - {col[1]} ({col[2]})")

# 5. Movimientos
print("\n[5] MOVIMIENTOS DE INVENTARIO:")
c.execute("SELECT COUNT(*) FROM movimiento_inventario")
mov = c.fetchone()[0]
print(f"    → movimiento_inventario: {mov} registros")

# 6. Ejemplo de datos
print("\n" + "=" * 80)
print("EJEMPLO DE DATOS REALES:")
print("=" * 80 + "\n")

# Requisiciones con mayor detalle
print("[Requisición más antigua]")
c.execute(
    """
    SELECT numero, fecha_solicitud, estado, COUNT(*) as items
    FROM requisiciones r
    LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
    GROUP BY r.id
    ORDER BY r.fecha_solicitud ASC
    LIMIT 1
"""
)
resultado = c.fetchone()
if resultado:
    print(f"  Número: {resultado[0]}")
    print(f"  Fecha: {resultado[1]}")
    print(f"  Estado: {resultado[2]}")
    print(f"  Items: {resultado[3]}")

# Órdenes de Compra
print("\n[Orden de Compra más antigua]")
c.execute(
    """
    SELECT numero, fecha_creacion, estado, COUNT(*) as items
    FROM ordenes_compra oc
    LEFT JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_id
    GROUP BY oc.id
    ORDER BY oc.fecha_creacion ASC
    LIMIT 1
"""
)
resultado = c.fetchone()
if resultado:
    print(f"  Número: {resultado[0]}")
    print(f"  Fecha: {resultado[1]}")
    print(f"  Estado: {resultado[2]}")
    print(f"  Items: {resultado[3]}")

print("\n" + "=" * 80)
print("[OK] Análisis completado")
print("=" * 80 + "\n")
