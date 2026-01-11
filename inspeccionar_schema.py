#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect(r"backups\almacen_pinfra_COMPLETO_20260108_085029.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(requisiciones)")
print("COLUMNAS EN requisiciones:")
for row in cursor.fetchall():
    print(f"  - {row[1]} ({row[2]})")

print("\n" + "-" * 50 + "\n")

cursor.execute("PRAGMA table_info(ordenes_compra)")
print("COLUMNAS EN ordenes_compra:")
for row in cursor.fetchall():
    print(f"  - {row[1]} ({row[2]})")

print("\n" + "-" * 50 + "\n")

cursor.execute("PRAGMA table_info(requisiciones_detalle)")
print("COLUMNAS EN requisiciones_detalle:")
for row in cursor.fetchall():
    print(f"  - {row[1]} ({row[2]})")

conn.close()
