#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("Columnas en requisiciones:")
cursor.execute("PRAGMA table_info(requisiciones)")
for row in cursor.fetchall():
    print(f"  {row[1]}: {row[2]}")

print("\nPrimer registro como ejemplo:")
cursor.execute("SELECT * FROM requisiciones LIMIT 1")
cols = [description[0] for description in cursor.description]
row = cursor.fetchone()
if row:
    for col, val in zip(cols, row):
        print(f"  {col}: {val}")

print("\n" + "=" * 50)
print("\nTablas disponibles que podrían tener monto/precio:")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
for tabla in cursor.fetchall():
    tabla_name = tabla[0]
    if (
        "precio" in tabla_name.lower()
        or "costo" in tabla_name.lower()
        or "monto" in tabla_name.lower()
    ):
        print(f"  - {tabla_name}")

print("\n" + "=" * 50)
print("\nTablas relacionadas a productos:")
cursor.execute("PRAGMA table_info(productos)")
print("Columnas en productos:")
for row in cursor.fetchall():
    print(f"  {row[1]}: {row[2]}")

conn.close()
