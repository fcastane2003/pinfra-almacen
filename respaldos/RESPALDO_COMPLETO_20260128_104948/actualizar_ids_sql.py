#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para actualizar IDs de requisiciones usando SQL directo
SQLite permite actualizar PRIMARY KEY con PRAGMA foreign_keys=OFF
"""

import sqlite3
import openpyxl

# Path a la BD
db_path = "instance/almacen_pinfra.db"

print("[*] Leyendo archivo Excel...")
wb = openpyxl.load_workbook("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")
ws = wb.active

# Crear mapeo: numero_requisicion -> new_id
mapeo_numeros = {}
for idx, row in enumerate(ws.iter_rows(min_row=2, max_row=131, values_only=True), 1):
    new_id = row[0]  # Columna A (ID nuevo)
    numero_correcto = row[2]  # Columna C (Número CORRECTO)
    mapeo_numeros[numero_correcto] = new_id

print(f"[OK] Mapeo cargado: {len(mapeo_numeros)} registros")

# Conectar a SQLite
print("\n[*] Conectando a base de datos...")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Deshabilitar foreign keys para poder actualizar PKs
cursor.execute("PRAGMA foreign_keys=OFF")

print("[*] Foreign keys deshabilitadas")

# Obtener mapa ID actual -> ID nuevo
print("[*] Obteniendo mapa de cambios...")
cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id")
requisiciones_actuales = cursor.fetchall()

cambios = {}
for id_actual, numero in requisiciones_actuales:
    if numero in mapeo_numeros:
        id_nuevo = mapeo_numeros[numero]
        if id_actual != id_nuevo:
            cambios[id_actual] = id_nuevo

print(f"[OK] Cambios a realizar: {len(cambios)}")

if len(cambios) > 0:
    print("\nPrimeros 5 cambios:")
    for i, (id_act, id_nuevo) in enumerate(list(cambios.items())[:5]):
        cursor.execute("SELECT numero FROM requisiciones WHERE id = ?", (id_act,))
        numero = cursor.fetchone()[0]
        print(f"  {numero}: ID {id_act} --> {id_nuevo}")

    print("\n" + "=" * 70)
    print("[*] APLICANDO CAMBIOS...")
    print("=" * 70)

    # Usar tabla temporal para hacer los cambios
    # Crear tabla backup
    cursor.execute("ALTER TABLE requisiciones RENAME TO requisiciones_backup")
    print("[+] Tabla renombrada a backup")

    # Crear nueva tabla con mismo esquema
    cursor.execute(
        """
    CREATE TABLE requisiciones (
        id INTEGER PRIMARY KEY,
        numero TEXT NOT NULL UNIQUE,
        solicitante_id INTEGER,
        supervisor_id INTEGER,
        coordinador_id INTEGER,
        almacen_id INTEGER,
        semana TEXT,
        turno_id INTEGER,
        area_id INTEGER,
        ubicacion_destino TEXT,
        destino TEXT,
        fecha_solicitud DATETIME,
        fecha_aprobacion DATETIME,
        fecha_entrega DATETIME,
        estado TEXT,
        tipo_entrega TEXT,
        razon_rechazo TEXT,
        observaciones TEXT,
        creado_en DATETIME,
        actualizado_en DATETIME
    )
    """
    )
    print("[+] Nueva tabla creada")

    # Copiar datos con IDs mapeados
    cursor.execute(
        """
    INSERT INTO requisiciones
    SELECT 
        CASE 
            WHEN id IN ({})  
            THEN {}[id]
            ELSE id
        END as new_id,
        numero,
        solicitante_id,
        supervisor_id,
        coordinador_id,
        almacen_id,
        semana,
        turno_id,
        area_id,
        ubicacion_destino,
        destino,
        fecha_solicitud,
        fecha_aprobacion,
        fecha_entrega,
        estado,
        tipo_entrega,
        razon_rechazo,
        observaciones,
        creado_en,
        actualizado_en
    FROM requisiciones_backup
    ORDER BY new_id
    """.format(
            ",".join(str(k) for k in cambios.keys()), str(cambios)
        )
    )

    # Hacer commit
    conn.commit()
    print("[+] Datos copiados y mapeados")

    # Eliminar tabla backup
    cursor.execute("DROP TABLE requisiciones_backup")
    conn.commit()
    print("[+] Tabla backup eliminada")

    # Reabilitar foreign keys
    cursor.execute("PRAGMA foreign_keys=ON")
    conn.commit()

    print("\n[OK] EXITO! Base de datos actualizada correctamente")

    # Verificar resultado
    print("\n" + "=" * 70)
    print("VERIFICACION FINAL:")
    print("=" * 70)

    cursor.execute("SELECT COUNT(*) FROM requisiciones")
    total = cursor.fetchone()[0]
    print(f"Total de requisiciones: {total}")

    print("\nUltimas 5 (orden DESC por ID):")
    cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id DESC LIMIT 5")
    for id_req, numero in cursor.fetchall():
        print(f"  ID {id_req:3d} | {numero}")

    print("\nPrimeras 5 (orden ASC por ID):")
    cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id ASC LIMIT 5")
    for id_req, numero in cursor.fetchall():
        print(f"  ID {id_req:3d} | {numero}")

else:
    print("\n[OK] No hay cambios que realizar")

conn.close()
print("\n[OK] Conexion cerrada")
