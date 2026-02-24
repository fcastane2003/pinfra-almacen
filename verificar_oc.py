#!/usr/bin/env python3
import sqlite3
import os

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Ver todas las órdenes de compra diferentes
print("ORDENES DE COMPRA EN LA BASE DE DATOS:")
print("=" * 80)
cursor.execute(
    """
    SELECT DISTINCT numero, COUNT(*) as cantidad_items
    FROM ordenes_compra
    GROUP BY numero
    ORDER BY numero
"""
)

for row in cursor.fetchall():
    print(f"  {row['numero']:<35} Items: {row['cantidad_items']}")

# Verificar fechas
print("\n\nFECHAS Y DETALLES DE ORDENES DE COMPRA:")
print("=" * 80)
cursor.execute(
    """
    SELECT numero, fecha_creacion, estado, COUNT(*) as items, SUM(total) as total
    FROM ordenes_compra
    GROUP BY numero, fecha_creacion, estado
    ORDER BY fecha_creacion DESC
"""
)

for row in cursor.fetchall():
    print(
        f"  {row['numero']:<35} Fecha: {row['fecha_creacion']:<15} Estado: {row['estado']:<15} Total: ${row['total']:>12,.2f}"
    )

conn.close()
