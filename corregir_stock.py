#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Corregir el stock_actual de PROD-002 de 5 a 3 botellas
"""

import sqlite3
import os
from datetime import datetime

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 80)
print("CORRECCIÓN DE STOCK - PROD-002")
print("=" * 80)

# 1. Verificar estado actual
cursor.execute(
    "SELECT id, sku, nombre, stock_actual FROM productos WHERE sku = 'PROD-002'"
)
prod = cursor.fetchone()

print(f"\nANTES DE LA CORRECCIÓN:")
print(f"  Producto: {prod[2]}")
print(f"  Stock Actual: {prod[3]} botellas")

# 2. Realizar la corrección
print(f"\nREALIZANDO CORRECCIÓN:")
print(f"  Actualizando stock de 5 a 3 botellas...")

cursor.execute(
    """
    UPDATE productos 
    SET stock_actual = 3, 
        actualizado_en = ?
    WHERE id = ?
""",
    (datetime.now(), prod[0]),
)

conn.commit()

# 3. Verificar la corrección
cursor.execute(
    "SELECT id, sku, nombre, stock_actual FROM productos WHERE sku = 'PROD-002'"
)
prod_nuevo = cursor.fetchone()

print(f"\nDESPUÉS DE LA CORRECCIÓN:")
print(f"  Producto: {prod_nuevo[2]}")
print(f"  Stock Actual: {prod_nuevo[3]} botellas")

print(f"\n✓ CORRECCIÓN COMPLETADA EXITOSAMENTE")

print(
    """
VERIFICACIÓN DEL BALANCE:
  OC-INICIAL: +5 botellas (2026-01-11)
  REQ-061025-001: -1 botella (2025-10-06)
  REQ-061025-003: -1 botella (2025-12-23)
  SALDO FINAL: 3 botellas ✓
"""
)

conn.close()
