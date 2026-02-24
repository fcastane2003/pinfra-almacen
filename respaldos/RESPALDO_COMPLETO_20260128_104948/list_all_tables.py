#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Listar TODAS las tablas exactamente como están
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = cursor.fetchall()

print("TABLAS EN LA BD:")
for table in tables:
    table_name = table[0]
    print(f"\n  [{table_name}]")

    # Columnas
    cursor.execute(f"PRAGMA table_info([{table_name}])")
    cols = cursor.fetchall()
    print(f"    Columnas ({len(cols)}):")
    for col in cols:
        col_name, col_type = col[1], col[2]
        print(f"      - {col_name} ({col_type})")

conn.close()
