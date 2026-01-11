#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sqlite3

db_actual = r"c:\Users\francisco.castaneda\almacen-pinfra\almacen_pinfra.db"

conn = sqlite3.connect(db_actual)
cursor = conn.cursor()

# Primero verificar qué turnos hay en la BD
print("Turnos disponibles:")
cursor.execute("SELECT id, nombre FROM turnos")
for id_turno, nombre_turno in cursor.fetchall():
    print(f"  ID {id_turno}: {nombre_turno}")

print("\nAreas disponibles:")
cursor.execute("SELECT id, nombre FROM areas")
for id_area, nombre_area in cursor.fetchall():
    print(f"  ID {id_area}: {nombre_area}")

# Actualizar Oralia con área y turno
print("\n" + "=" * 50)
print("Actualizando Oralia Martinez...")

cursor.execute(
    """
    UPDATE usuarios 
    SET area_id = 1, turno_id = 2 
    WHERE username = 'oralia.martinez'
"""
)

conn.commit()
print(f"Filas actualizadas: {cursor.rowcount}")

# Verificar el cambio
cursor.execute(
    """
    SELECT id, username, nombre, area_id, turno_id 
    FROM usuarios 
    WHERE username = 'oralia.martinez'
"""
)

row = cursor.fetchone()
if row:
    print(f"\n✓ Usuario actualizado:")
    print(f"  Username: {row[1]}")
    print(f"  Nombre: {row[2]}")
    print(f"  Área ID: {row[3]}")
    print(f"  Turno ID: {row[4]}")

conn.close()
print("\n✓ Cambios guardados en BD")
