#!/usr/bin/env python3
"""Verificar datos en tabla de proveedores"""

import sqlite3

db_file = "instance/almacen_pinfra.db"
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

# Contar proveedores
cursor.execute("SELECT COUNT(*) FROM proveedores")
count = cursor.fetchone()[0]
print(f"Total de proveedores: {count}")

if count > 0:
    # Ver columnas
    cursor.execute("PRAGMA table_info(proveedores)")
    cols = cursor.fetchall()
    print(f"\nColumnas en tabla proveedores:")
    for col in cols:
        print(f"  - {col[1]} ({col[2]})")

    # Ver datos
    cursor.execute("SELECT id, nombre, codigo, activo FROM proveedores LIMIT 3")
    print(f"\nPrimeros 3 proveedores:")
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}, Nombre: {row[1]}, Código: {row[2]}, Activo: {row[3]}")

conn.close()
