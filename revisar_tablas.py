#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("almacen.db")
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Ver estructura de ordenes_compra
print("=" * 80)
print("ESTRUCTURA: ordenes_compra")
print("=" * 80)
cursor.execute("PRAGMA table_info(ordenes_compra)")
for col in cursor.fetchall():
    print(f"  {col['name']:<25} {col['type']:<15} null={col['notnull']}")

# Ver primeros registros
print("\n" + "=" * 80)
print("PRIMEROS REGISTROS: ordenes_compra")
print("=" * 80)
cursor.execute("SELECT * FROM ordenes_compra LIMIT 2")
for row in cursor.fetchall():
    for col in row.keys():
        print(f"  {col}: {row[col]}")
    print()

# Ver estructura de ordenes_compra_detalle
print("=" * 80)
print("ESTRUCTURA: ordenes_compra_detalle")
print("=" * 80)
cursor.execute("PRAGMA table_info(ordenes_compra_detalle)")
for col in cursor.fetchall():
    print(f"  {col['name']:<25} {col['type']:<15} null={col['notnull']}")

# Ver primeros registros
print("\n" + "=" * 80)
print("PRIMEROS REGISTROS: ordenes_compra_detalle")
print("=" * 80)
cursor.execute("SELECT * FROM ordenes_compra_detalle LIMIT 2")
for row in cursor.fetchall():
    for col in row.keys():
        print(f"  {col}: {row[col]}")
    print()

conn.close()
