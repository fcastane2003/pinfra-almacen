#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sqlite3
import os

db_path = r"c:\Users\francisco.castaneda\almacen-pinfra\almacen_pinfra.db"

print("=" * 80)
print("VERIFICACION RAPIDA DE BD")
print("=" * 80)

if not os.path.exists(db_path):
    print(f"ERROR: BD no existe en {db_path}")
    exit(1)

print(f"\n✓ BD existe: {db_path}")
print(f"✓ Tamaño: {os.path.getsize(db_path)} bytes")

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Verificar tabla usuarios
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    total = cursor.fetchone()[0]
    print(f"✓ Total usuarios en BD: {total}")

    # Buscar los 4 usuarios
    cursor.execute(
        """
        SELECT id, username, nombre 
        FROM usuarios 
        WHERE username IN ("arcelia.castaneda", "cristina.sanchez", "sebastian.perez", "oralia.martinez")
    """
    )

    usuarios = cursor.fetchall()
    print(f"✓ Los 4 usuarios encontrados: {len(usuarios)}/4")

    for u in usuarios:
        print(f"   - ID {u[0]}: {u[1]} ({u[2]})")

    conn.close()

    if len(usuarios) == 4:
        print("\n✅ BD CONTIENE LOS 4 USUARIOS")
    else:
        print(f"\n⚠️  Solo hay {len(usuarios)} de los 4 usuarios")

except Exception as e:
    print(f"❌ ERROR: {e}")
