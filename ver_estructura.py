#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3
import os

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("ESTRUCTURA DE ordenes_compra:")
print("=" * 80)
cursor.execute("PRAGMA table_info(ordenes_compra)")
for col in cursor.fetchall():
    print(f"  {col[1]:<25} {col[2]:<15}")

print("\nPRIMER REGISTRO:")
print("=" * 80)
cursor.execute("SELECT * FROM ordenes_compra LIMIT 1")
cols = [description[0] for description in cursor.description]
row = cursor.fetchone()
if row:
    for i, col in enumerate(cols):
        print(f"  {col}: {row[i]}")

print("\n" + "=" * 80)
print("ESTRUCTURA DE ordenes_compra_detalle:")
print("=" * 80)
cursor.execute("PRAGMA table_info(ordenes_compra_detalle)")
for col in cursor.fetchall():
    print(f"  {col[1]:<25} {col[2]:<15}")

print("\nPRIMER REGISTRO:")
print("=" * 80)
cursor.execute("SELECT * FROM ordenes_compra_detalle LIMIT 1")
cols = [description[0] for description in cursor.description]
row = cursor.fetchone()
if row:
    for i, col in enumerate(cols):
        print(f"  {col}: {row[i]}")

conn.close()
