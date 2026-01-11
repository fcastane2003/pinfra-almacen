#!/usr/bin/env python
# -*- coding: utf-8 -*-

import shutil
import os
import sqlite3

print("=" * 80)
print("RESOLVER PROBLEMA DE BD - COPIAR BD CORRECTA A INSTANCIA")
print("=" * 80)

# Rutas
bd_agent = r"c:\Users\francisco.castaneda\almacen-pinfra\almacen_pinfra.db"
bd_flask = r"c:\Users\francisco.castaneda\almacen-pinfra\instance\almacen_pinfra.db"

print(f"\nBD que Agent modificó: {bd_agent}")
print(f"  Existe: {os.path.exists(bd_agent)}")
if os.path.exists(bd_agent):
    print(f"  Tamaño: {os.path.getsize(bd_agent)} bytes")
    # Verificar contenido
    conn = sqlite3.connect(bd_agent)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    total = cursor.fetchone()[0]
    conn.close()
    print(f"  Usuarios: {total}")

print(f"\nBD que Flask usa: {bd_flask}")
print(f"  Existe: {os.path.exists(bd_flask)}")
if os.path.exists(bd_flask):
    print(f"  Tamaño: {os.path.getsize(bd_flask)} bytes")
    # Verificar contenido
    conn = sqlite3.connect(bd_flask)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    total = cursor.fetchone()[0]
    conn.close()
    print(f"  Usuarios: {total}")

# Copiar la BD correcta
print(f"\n" + "=" * 80)
print("SOLUCIÓN: Copiar BD correcta a carpeta instance/")
print("=" * 80)

# Hacer backup de la vieja
if os.path.exists(bd_flask):
    backup = bd_flask + ".bak_" + os.path.basename(bd_flask)
    print(f"\n✓ Respaldo de BD vieja: {backup}")
    shutil.copy2(bd_flask, backup)
    print(f"  OK - tamaño: {os.path.getsize(backup)} bytes")

# Copiar la nueva
print(f"\n✓ Copiando BD correcta a instance/")
shutil.copy2(bd_agent, bd_flask)
print(f"  OK - tamaño: {os.path.getsize(bd_flask)} bytes")

# Verificar
print(f"\nVERIFICACIÓN FINAL:")
conn = sqlite3.connect(bd_flask)
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM usuarios")
total_usuarios = cursor.fetchone()[0]
cursor.execute(
    """
    SELECT COUNT(*) FROM usuarios 
    WHERE username IN ("arcelia.castaneda", "cristina.sanchez", "sebastian.perez", "oralia.martinez")
"""
)
total_recuperados = cursor.fetchone()[0]
conn.close()

print(f"  Total usuarios: {total_usuarios}")
print(f"  4 usuarios recuperados: {total_recuperados}/4")

if total_recuperados == 4:
    print("\n✅ BD RESUELTA - Flask ahora verá los 4 usuarios")
    print("   Reinicia el servidor para que los cambios tomen efecto")
else:
    print("\n❌ ERROR: Los usuarios aún no están completos")

print("=" * 80)
