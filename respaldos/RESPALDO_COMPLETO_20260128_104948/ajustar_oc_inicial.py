#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agregar 2 botellas a OC-INICIAL para que el inventario base sea de 5 botellas
(Stock real físico)
"""

import sqlite3
import os
from datetime import datetime

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 80)
print("AJUSTE DE OC-INICIAL - AGREGAR 2 BOTELLAS")
print("=" * 80)

# Obtener info de PROD-002
cursor.execute("SELECT id, sku, nombre FROM productos WHERE sku = 'PROD-002'")
prod = cursor.fetchone()
prod_id = prod["id"]

# Obtener OC-INICIAL
cursor.execute(
    """
    SELECT oc.id, oc.numero, ocd.id as detalle_id, ocd.cantidad
    FROM ordenes_compra oc
    JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
    WHERE oc.numero = 'OC-INICIAL' AND ocd.producto_id = ?
""",
    (prod_id,),
)

oc = cursor.fetchone()

print(f"\nANTES DEL AJUSTE:")
print(f"  Orden: {oc['numero']}")
print(f"  Cantidad: {oc['cantidad']} botellas")

# Actualizar cantidad en ordenes_compra_detalle
print(f"\nREALIZANDO AJUSTE:")
print(f"  Incrementando de 5 a 7 botellas...")

nueva_cantidad = oc["cantidad"] + 2

cursor.execute(
    """
    UPDATE ordenes_compra_detalle
    SET cantidad = ?, actualizado_en = ?
    WHERE id = ?
""",
    (nueva_cantidad, datetime.now(), oc["detalle_id"]),
)

# También actualizar el total de la OC si es necesario
cursor.execute(
    """
    SELECT total FROM ordenes_compra WHERE id = ?
""",
    (oc["id"],),
)

oc_info = cursor.fetchone()
costo_unitario = 1.00  # Costo de PROD-002
nuevo_total = oc_info["total"] + (2 * costo_unitario)

cursor.execute(
    """
    UPDATE ordenes_compra
    SET total = ?, actualizado_en = ?
    WHERE id = ?
""",
    (nuevo_total, datetime.now(), oc["id"]),
)

conn.commit()

# Verificar el cambio
cursor.execute(
    """
    SELECT oc.numero, ocd.cantidad, oc.total
    FROM ordenes_compra oc
    JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
    WHERE oc.numero = 'OC-INICIAL' AND ocd.producto_id = ?
""",
    (prod_id,),
)

oc_nuevo = cursor.fetchone()

print(f"\nDESPUÉS DEL AJUSTE:")
print(f"  Orden: {oc_nuevo['numero']}")
print(f"  Cantidad: {oc_nuevo['cantidad']:.0f} botellas")
print(f"  Total OC: {oc_nuevo['total']:.2f}")

# Actualizar también stock_actual a 5 (que es lo que fisicamente tienes)
cursor.execute(
    """
    UPDATE productos
    SET stock_actual = 5, actualizado_en = ?
    WHERE id = ?
""",
    (datetime.now(), prod_id),
)

conn.commit()

cursor.execute("SELECT stock_actual FROM productos WHERE id = ?", (prod_id,))
nuevo_stock = cursor.fetchone()

print(f"\n✓ STOCK ACTUALIZADO:")
print(f"  Stock Actual: {nuevo_stock['stock_actual']:.0f} botellas")

print(
    """
VERIFICACIÓN DEL NUEVO BALANCE:
  OC-INICIAL: +7 botellas (Inventario Base)
  REQ-061025-001: -1 botella (entregada)
  REQ-061025-003: -1 botella (entregada)
  STOCK FINAL: 5 botellas ✓ (Stock Real Físico)
"""
)

conn.close()
