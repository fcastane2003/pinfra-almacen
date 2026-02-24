#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3
import os

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Obtener ID de PROD-002
cursor.execute("SELECT id FROM productos WHERE sku = 'PROD-002'")
prod_id = cursor.fetchone()["id"]

print("=" * 80)
print("ANÁLISIS COMPLETO DE MOVIMIENTOS - PROD-002")
print("=" * 80)

# Movimientos en movimientos_inventario
print("\nMovimientos en tabla movimientos_inventario:")
print("-" * 80)
cursor.execute(
    """
    SELECT 
        tipo,
        cantidad,
        referencia_tipo,
        referencia_id,
        observaciones,
        fecha
    FROM movimientos_inventario
    WHERE producto_id = ?
    ORDER BY fecha
""",
    (prod_id,),
)

movimientos = cursor.fetchall()

if movimientos:
    for mov in movimientos:
        print(
            f"Tipo: {mov['tipo']:<10} | Cantidad: {mov['cantidad']:<5.0f} | "
            f"Ref: {mov['referencia_tipo']} ({mov['referencia_id']}) | {mov['fecha'][:10]}"
        )
else:
    print("❌ No hay movimientos en movimientos_inventario")

# Movimientos en movimiento_inventario (singular)
print("\nMovimientos en tabla movimiento_inventario:")
print("-" * 80)
cursor.execute(
    """
    SELECT 
        tipo,
        cantidad,
        observaciones,
        fecha
    FROM movimiento_inventario
    WHERE producto_id = ?
    ORDER BY fecha
""",
    (prod_id,),
)

movimientos2 = cursor.fetchall()

if movimientos2:
    for mov in movimientos2:
        print(
            f"Tipo: {mov['tipo']:<10} | Cantidad: {mov['cantidad']:<5.0f} | {mov['fecha'][:10]}"
        )
else:
    print("❌ No hay movimientos en movimiento_inventario")

# Resumen
print("\n" + "=" * 80)
print("RESUMEN")
print("=" * 80)

print(
    """
HALLAZGOS:
1. OC-INICIAL: 5 botellas (completada)
2. Requisiciones Entregadas: 2 botellas
   - REQ-061025-001: 1 botella
   - REQ-061025-003: 1 botella
3. Stock Actual en BD: 5 botellas
4. Stock Esperado: 5 - 2 = 3 botellas

PROBLEMA: El stock_actual NO se actualiza automáticamente cuando se entregan requisiciones.
El valor de 5 botellas está OBSOLETO.

SOLUCIÓN:
Necesito recalcular el stock correcto:
  - Recibido por OC: 5 botellas
  - Entregado por Requisiciones: 2 botellas
  - STOCK CORRECTO: 3 botellas

Debo actualizar productos.stock_actual = 3 para PROD-002
"""
)

conn.close()
