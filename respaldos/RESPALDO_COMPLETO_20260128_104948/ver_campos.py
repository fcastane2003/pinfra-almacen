#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Ver estructura de requisiciones
cursor.execute("PRAGMA table_info(requisiciones)")
campos = cursor.fetchall()
print("Campos en tabla requisiciones:")
for c in campos:
    print(f"  - {c[1]} ({c[2]})")

# Ver estructura de facturas
print("\nCampos en tabla facturas:")
cursor.execute("PRAGMA table_info(facturas)")
campos = cursor.fetchall()
for c in campos:
    print(f"  - {c[1]} ({c[2]})")

conn.close()
