#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Contar órdenes totales
cursor.execute("SELECT COUNT(*) FROM ordenes_compra")
total = cursor.fetchone()[0]

# Ver campos de tabla ordenes
print(f"ANÁLISIS DE ÓRDENES DE COMPRA")
print(f"=" * 60)
print(f"Total de órdenes: {total}")

# Verificar campos
cursor.execute("PRAGMA table_info(ordenes_compra)")
campos = cursor.fetchall()
campos_nombres = [c[1] for c in campos]
print(f"\nCampos en tabla ordenes_compra:")
for campo in campos_nombres:
    print(f"  - {campo}")

# Ver primeros 5 órdenes
print(f"\nPrimeros 5 órdenes:")
cursor.execute(
    """
SELECT id, numero, fecha_creacion, total, estado
FROM ordenes_compra 
ORDER BY id 
LIMIT 5
"""
)
for row in cursor.fetchall():
    print(f"{row[0]} | {row[1]} | {row[2]} | ${row[3]} | {row[4]}")

# Contar estados
print(f"\nÓrdenes por estado:")
cursor.execute(
    """
SELECT estado, COUNT(*) as cantidad
FROM ordenes_compra
GROUP BY estado
"""
)
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]}")

conn.close()
