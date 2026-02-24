#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para analizar cuáles requisiciones tienen detalles
y cuáles están vacías
"""

import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
c = conn.cursor()

print("\n=== ANÁLISIS DE REQUISICIONES CON/SIN DETALLES ===\n")

# Todas las requisiciones
c.execute("SELECT COUNT(*) FROM requisiciones")
total_req = c.fetchone()[0]
print(f"Total de requisiciones: {total_req}\n")

# Requisiciones CON detalles
c.execute(
    """
    SELECT COUNT(DISTINCT requisicion_id) FROM requisiciones_detalle
"""
)
with_details = c.fetchone()[0]
print(f"Requisiciones CON detalles: {with_details}")

# Requisiciones SIN detalles
without_details = total_req - with_details
print(f"Requisiciones SIN detalles: {without_details}\n")

# Listar IDs sin detalles
print("=== IDs SIN DETALLES ===")
c.execute(
    """
    SELECT r.id FROM requisiciones r 
    WHERE r.id NOT IN (SELECT DISTINCT requisicion_id FROM requisiciones_detalle)
    ORDER BY r.id
"""
)
sin_detalles = c.fetchall()
print(f"IDs sin detalles: {[row[0] for row in sin_detalles]}")

print(f"\nTotal sin detalles: {len(sin_detalles)}")

conn.close()
