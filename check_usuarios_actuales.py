#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sqlite3

db_actual = r"c:\Users\francisco.castaneda\almacen-pinfra\almacen_pinfra.db"

conn = sqlite3.connect(db_actual)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Buscar los usuarios que deben existir
cursor.execute(
    """
    SELECT id, username, nombre, email, telefono, rol_id, area_id, turno_id 
    FROM usuarios 
    WHERE nombre LIKE '%arcelia%' OR nombre LIKE '%Arcelia%'
       OR nombre LIKE '%cristina%' OR nombre LIKE '%Cristina%'
       OR nombre LIKE '%sebastian%' OR nombre LIKE '%Sebastian%'
       OR nombre LIKE '%oralia%' OR nombre LIKE '%Oralia%'
    ORDER BY nombre
"""
)

print("Usuarios encontrados en BD actual:")
print("=" * 100)
for row in cursor.fetchall():
    print(
        f"ID: {row['id']:<3} | Username: {row['username']:<25} | Nombre: {row['nombre']:<30}"
    )
    print(f"  Email: {row['email']}, Teléfono: {row['telefono']}")
    print(
        f"  Rol ID: {row['rol_id']}, Área ID: {row['area_id']}, Turno ID: {row['turno_id']}"
    )
    print()

conn.close()
