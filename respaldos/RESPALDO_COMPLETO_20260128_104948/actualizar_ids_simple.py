#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script simple para actualizar IDs de requisiciones
Usa transacciones para cambiar las PKs correctamente
"""

import sqlite3
import openpyxl

db_path = "instance/almacen_pinfra.db"

print("[*] Leyendo archivo Excel...")
wb = openpyxl.load_workbook("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")
ws = wb.active

# Mapeo: numero -> id_nuevo_deseado
mapeo = {}
for row in ws.iter_rows(min_row=2, max_row=131, values_only=True):
    id_nuevo = row[0]
    numero = row[2]
    mapeo[numero] = id_nuevo

print(f"[OK] Mapa cargado: {len(mapeo)} registros\n")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Desabilitar FKs
cursor.execute("PRAGMA foreign_keys=OFF")

print("[*] Obteniendo estado actual de la BD...")
cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id")
datos_actuales = {numero: id_actual for id_actual, numero in cursor.fetchall()}

# Calcular cambios necesarios
cambios_a_hacer = {}
for numero, id_deseado in mapeo.items():
    if numero in datos_actuales:
        id_actual = datos_actuales[numero]
        if id_actual != id_deseado:
            cambios_a_hacer[id_actual] = (id_deseado, numero)

print(f"[OK] Cambios necesarios: {len(cambios_a_hacer)}\n")

if cambios_a_hacer:
    # Mostrar primeros cambios
    print("Primeros 5 cambios:")
    for i, (id_act, (id_nuevo, numero)) in enumerate(list(cambios_a_hacer.items())[:5]):
        print(f"  {numero}: ID {id_act} --> {id_nuevo}")

    print("\n" + "=" * 70)
    print("[*] Haciendo cambios en la BD...")
    print("=" * 70 + "\n")

    # Crear tabla temporal con mismo esquema
    cursor.execute(
        """
    CREATE TEMPORARY TABLE temp_req AS 
    SELECT * FROM requisiciones
    """
    )

    # Crear tabla nueva
    cursor.execute(
        """
    CREATE TABLE requisiciones_new (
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

    # Insertar datos con IDs mapeados
    for id_ant, (id_nuevo, _) in cambios_a_hacer.items():
        cursor.execute(
            f"""
        INSERT INTO requisiciones_new
        SELECT {id_nuevo} as id, * FROM requisiciones 
        WHERE id = {id_ant}
        """
        )

    # Insertar registros sin cambios
    ids_sin_cambio = set(datos_actuales.values()) - set(
        c[0] for c in cambios_a_hacer.keys()
    )
    if ids_sin_cambio:
        placeholders = ",".join("?" * len(ids_sin_cambio))
        cursor.execute(
            f"""
        INSERT INTO requisiciones_new
        SELECT * FROM requisiciones
        WHERE id IN ({placeholders})
        """,
            list(ids_sin_cambio),
        )

    # Reemplazar tabla original
    cursor.execute("DROP TABLE requisiciones")
    cursor.execute("ALTER TABLE requisiciones_new RENAME TO requisiciones")

    # Commit
    conn.commit()
    print(f"[OK] {len(cambios_a_hacer)} registros actualizados correctamente\n")

    # Reabilitar FKs
    cursor.execute("PRAGMA foreign_keys=ON")
    conn.commit()

    # Verificacion
    print("=" * 70)
    print("VERIFICACION FINAL:")
    print("=" * 70 + "\n")

    cursor.execute("SELECT COUNT(*) FROM requisiciones")
    total = cursor.fetchone()[0]
    print(f"Total: {total} requisiciones\n")

    print("Ultimas 5 (DESC por ID):")
    cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id DESC LIMIT 5")
    for id_req, numero in cursor.fetchall():
        print(f"  ID {id_req:3d} | {numero}")

    print("\nPrimeras 5 (ASC por ID):")
    cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id ASC LIMIT 5")
    for id_req, numero in cursor.fetchall():
        print(f"  ID {id_req:3d} | {numero}")
else:
    print("[OK] No hay cambios que realizar")

conn.close()
print("\n[OK] Completado")
