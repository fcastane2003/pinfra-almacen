#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("Columnas en requisiciones_detalle:")
cursor.execute("PRAGMA table_info(requisiciones_detalle)")
for row in cursor.fetchall():
    print(f"  {row[1]}: {row[2]}")

print("\nPrimer registro como ejemplo:")
cursor.execute("SELECT * FROM requisiciones_detalle LIMIT 1")
cols = [description[0] for description in cursor.description]
row = cursor.fetchone()
if row:
    for col, val in zip(cols, row):
        print(f"  {col}: {val}")

conn.close()
