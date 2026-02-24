#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Contar productos totales
cursor.execute("SELECT COUNT(*) FROM productos")
total = cursor.fetchone()[0]

# Contar productos con stock
cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual > 0")
con_stock = cursor.fetchone()[0]

print(f"ANÁLISIS DE PRODUCTOS PEPS/FIFO")
print(f"=" * 50)
print(f"Total de productos en BD: {total}")
print(f"Productos con stock: {con_stock}")
print(f"Productos sin stock: {total - con_stock}")

# Verificar campos que necesitan
print(f"\n¿Campos necesarios?")
cursor.execute("PRAGMA table_info(productos)")
campos = cursor.fetchall()
campos_nombres = [c[1] for c in campos]
print(f'Campos disponibles: {", ".join(campos_nombres[:10])}...')

# Ver primeros 5 productos con stock
print(f"\nPrimeros 5 productos con stock:")
cursor.execute(
    """
SELECT id, sku, nombre, stock_actual, costo_promedio
FROM productos 
WHERE stock_actual > 0 
ORDER BY id 
LIMIT 5
"""
)
for row in cursor.fetchall():
    valor_total = (row[3] or 0) * (row[4] or 0)
    print(
        f"{row[0]} | {row[1]} | {row[2][:30]} | Stock: {row[3]} | Costo: ${row[4]:.2f} | Total: ${valor_total:.2f}"
    )

conn.close()
