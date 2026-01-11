#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Buscar usuarios faltantes en BD nueva"""
import sqlite3
import sys
import io

# Configurar stdout para UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# Usuarios faltantes a buscar
usuarios_buscar = [
    "arcelia.castaneda",
    "arcelia.castañeda",
    "cristina.sanchez",
    "cristina.sánchez",
    "sebastian.perez",
    "sebastian.pérez",
]

# También buscar Oralia para completar sus datos
usuarios_especiales = ["oralia.martinez", "oralia.martinez"]

print("=" * 100)
print("BÚSQUEDA DE USUARIOS EN BD NUEVA")
print("=" * 100)

# Conectar a BD nueva
try:
    conn = sqlite3.connect(r"d:\Pako\almacen-pinfra\instance\almacen_pinfra.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    print(
        "\n✓ Conectado a BD nueva: d:\\Pako\\almacen-pinfra\\instance\\almacen_pinfra.db"
    )
except Exception as e:
    print(f"\n✗ Error conectando a BD nueva: {e}")
    sys.exit(1)

# Obtener todos los usuarios para análisis
print("\n" + "=" * 100)
print("TODOS LOS USUARIOS EN BD NUEVA:")
print("=" * 100)

cursor.execute(
    """
    SELECT 
        u.id, 
        u.codigo,
        u.nombre, 
        u.username,
        u.email,
        u.telefono,
        r.nombre as rol_nombre, 
        a.nombre as area_nombre, 
        t.nombre as turno_nombre
    FROM usuarios u 
    LEFT JOIN roles r ON u.rol_id = r.id 
    LEFT JOIN areas a ON u.area_id = a.id 
    LEFT JOIN turnos t ON u.turno_id = t.id 
    ORDER BY u.username
"""
)

usuarios_bd = cursor.fetchall()
print(f"\nTotal de usuarios en BD nueva: {len(usuarios_bd)}\n")

# Buscar los faltantes
usuarios_faltantes_encontrados = {}
for usuario in usuarios_bd:
    if usuario["username"].lower() in [u.lower() for u in usuarios_buscar]:
        usuarios_faltantes_encontrados[usuario["username"]] = usuario

# Buscar Oralia para completar datos
oralia_datos = None
for usuario in usuarios_bd:
    if "oralia" in usuario["username"].lower():
        oralia_datos = usuario
        break

# Mostrar Usuarios Faltantes Encontrados
print("=" * 100)
print("USUARIOS FALTANTES ENCONTRADOS EN BD NUEVA:")
print("=" * 100)

if usuarios_faltantes_encontrados:
    for username, user_data in usuarios_faltantes_encontrados.items():
        print(f"\n>>> {username.upper()}")
        print(f"    ID:           {user_data['id']}")
        print(f"    Código:       {user_data['codigo']}")
        print(f"    Nombre:       {user_data['nombre']}")
        print(f"    Email:        {user_data['email']}")
        print(f"    Teléfono:     {user_data['telefono']}")
        print(f"    Rol:          {user_data['rol_nombre'] or 'N/A'}")
        print(f"    Área:         {user_data['area_nombre'] or 'N/A'}")
        print(f"    Turno:        {user_data['turno_nombre'] or 'N/A'}")
else:
    print("\n✗ NINGUNO DE LOS 3 USUARIOS FALTANTES FUE ENCONTRADO EN BD NUEVA")

# Mostrar datos de Oralia para completar
print("\n" + "=" * 100)
print("DATOS DE ORALIA MARTINEZ (PARA COMPLETAR):")
print("=" * 100)

if oralia_datos:
    print(f"\n>>> ORALIA MARTINEZ")
    print(f"    ID:           {oralia_datos['id']}")
    print(f"    Código:       {oralia_datos['codigo']}")
    print(f"    Nombre:       {oralia_datos['nombre']}")
    print(f"    Username:     {oralia_datos['username']}")
    print(f"    Email:        {oralia_datos['email']}")
    print(f"    Teléfono:     {oralia_datos['telefono']}")
    print(f"    Rol:          {oralia_datos['rol_nombre'] or 'N/A'}")
    print(f"    Área:         {oralia_datos['area_nombre'] or 'N/A'}")
    print(f"    Turno:        {oralia_datos['turno_nombre'] or 'N/A'}")
else:
    print("\n✗ Oralia no encontrada en BD nueva")

# Mostrar lista completa para referencia
print("\n" + "=" * 100)
print("LISTA COMPLETA DE USUARIOS EN BD NUEVA (para referencia):")
print("=" * 100 + "\n")

for user in usuarios_bd:
    print(
        f"{user['username']:30s} | {user['nombre']:30s} | {user['rol_nombre'] or 'N/A':30s}"
    )

conn.close()
