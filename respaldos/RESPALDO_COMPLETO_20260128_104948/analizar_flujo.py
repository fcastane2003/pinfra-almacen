#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print(f"ANÁLISIS DE FLUJO - CADENA DE SUMINISTRO")
print(f"=" * 70)

# Movimientos
cursor.execute("SELECT COUNT(*) FROM movimientos_inventario")
total_movimientos = cursor.fetchone()[0]
print(f"\n1. MOVIMIENTOS DE INVENTARIO: {total_movimientos}")

cursor.execute("SELECT tipo, COUNT(*) FROM movimientos_inventario GROUP BY tipo")
for row in cursor.fetchall():
    print(f"   - {row[0]}: {row[1]}")

# Órdenes
cursor.execute("SELECT COUNT(*) FROM ordenes_compra")
total_ordenes = cursor.fetchone()[0]
print(f"\n2. ÓRDENES DE COMPRA: {total_ordenes}")

# Requisiciones
cursor.execute("SELECT COUNT(*) FROM requisiciones")
total_req = cursor.fetchone()[0]
print(f"\n3. REQUISICIONES: {total_req}")

cursor.execute("SELECT estado, COUNT(*) FROM requisiciones GROUP BY estado")
print("   Estados:")
for row in cursor.fetchall():
    print(f"   - {row[0]}: {row[1]}")

# Total del flujo
total_flujo = total_movimientos + total_ordenes + total_req
print(f"\n4. TOTAL ELEMENTOS EN FLUJO: {total_flujo}")

# Primeros 5 movimientos
print(f"\n5. PRIMEROS 5 MOVIMIENTOS:")
cursor.execute(
    """
SELECT id, tipo, fecha, cantidad
FROM movimientos_inventario
ORDER BY id
LIMIT 5
"""
)
for row in cursor.fetchall():
    print(f"   MOV-{row[0]} | {row[1]} | {row[2]} | Qty: {row[3]}")

conn.close()
