#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
c = conn.cursor()

print("\n=== ESTADO ACTUAL DE DETALLES ===\n")

# Ver detalles por ID específicos
ids_to_check = [52, 53, 101, 102, 64, 65]
for id_check in ids_to_check:
    c.execute(
        "SELECT COUNT(*) FROM requisiciones_detalle WHERE requisicion_id = ?",
        (id_check,),
    )
    count = c.fetchone()[0]
    print(f"ID {id_check}: {count} detalles")

# Total general
c.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total = c.fetchone()[0]
print(f"\nTotal detalles en BD: {total}")

# Detalles NULL
c.execute("SELECT COUNT(*) FROM requisiciones_detalle WHERE requisicion_id IS NULL")
null_count = c.fetchone()[0]
print(f"Detalles con requisicion_id NULL: {null_count}")

# Mostrar todos los IDs que tienen detalles
print("\n=== DETALLES POR REQUISICION ===\n")
c.execute(
    """
    SELECT requisicion_id, COUNT(*) as cantidad
    FROM requisiciones_detalle
    GROUP BY requisicion_id
    ORDER BY requisicion_id
"""
)
rows = c.fetchall()
for req_id, count in rows:
    print(f"ID {req_id}: {count} detalles")

conn.close()
