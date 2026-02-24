#!/usr/bin/env python
import sys
import sqlite3

# Conectar a la BD directamente sin Flask
conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Query 1: Get producto IDs from lotes with cantidad_disponible > 0
cursor.execute(
    """
    SELECT DISTINCT producto_id 
    FROM lotes 
    WHERE cantidad_disponible > 0
"""
)
productos_ids_con_lotes = cursor.fetchall()
producto_ids = [p[0] for p in productos_ids_con_lotes]

print(f"Productos con lotes disponibles: {len(producto_ids)}")
print(f"Primeros 10 IDs: {producto_ids[:10]}")

# Query 2: Get productos by those IDs
if producto_ids:
    placeholders = ",".join("?" * len(producto_ids))
    cursor.execute(
        f"""
        SELECT id, sku, nombre, stock_actual 
        FROM productos 
        WHERE id IN ({placeholders})
    """,
        producto_ids,
    )
    productos = cursor.fetchall()
    print(f"\nProductos encontrados con IN: {len(productos)}")
    for p in productos[:3]:
        print(f"  ID: {p[0]}, SKU: {p[1]}, Nombre: {p[2]}, Stock: {p[3]}")
else:
    print("\nNo hay producto_ids")

# Query 3: Check if stock_actual filter would return anything
cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual > 0")
count_with_stock = cursor.fetchone()[0]
print(f"\nProductos con stock_actual > 0: {count_with_stock}")

conn.close()
