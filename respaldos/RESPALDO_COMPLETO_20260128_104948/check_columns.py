#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Obtener columnas de requisiciones_detalle
cursor.execute("PRAGMA table_info(requisiciones_detalle)")
columns = cursor.fetchall()

print("Columnas en requisiciones_detalle:")
for col in columns:
    print(f"  - {col[1]} ({col[2]})")

conn.close()
