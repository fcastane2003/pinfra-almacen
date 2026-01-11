#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sqlite3

db = sqlite3.connect("instance/almacen_pinfra.db")
c = db.cursor()

print("\n" + "=" * 80)
print("ANALISIS DE ESTRUCTURA BD - TRAZABILIDAD PEPS/FIFO")
print("=" * 80 + "\n")

# Contar tablas clave
c.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%requisicion%'"
)
print("[TABLAS DE REQUISICIONES]")
for tabla in c.fetchall():
    c.execute(f"SELECT COUNT(*) FROM {tabla[0]}")
    count = c.fetchone()[0]
    print(f"  {tabla[0]}: {count} registros")

c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%orden%'")
print("\n[TABLAS DE ORDENES DE COMPRA]")
for tabla in c.fetchall():
    c.execute(f"SELECT COUNT(*) FROM {tabla[0]}")
    count = c.fetchone()[0]
    print(f"  {tabla[0]}: {count} registros")

c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%factura%'")
print("\n[TABLAS DE FACTURAS]")
for tabla in c.fetchall():
    c.execute(f"SELECT COUNT(*) FROM {tabla[0]}")
    count = c.fetchone()[0]
    print(f"  {tabla[0]}: {count} registros")

c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%lote%'")
print("\n[TABLA DE LOTES]")
for tabla in c.fetchall():
    c.execute(f"SELECT COUNT(*) FROM {tabla[0]}")
    count = c.fetchone()[0]
    print(f"  {tabla[0]}: {count} registros")

c.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%movimiento%'"
)
print("\n[TABLA DE MOVIMIENTOS]")
for tabla in c.fetchall():
    c.execute(f"SELECT COUNT(*) FROM {tabla[0]}")
    count = c.fetchone()[0]
    print(f"  {tabla[0]}: {count} registros")

print("\n" + "=" * 80)
print("[OK] Analisis completado")
print("=" * 80 + "\n")
