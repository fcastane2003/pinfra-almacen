#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sqlite3
from datetime import datetime

conn = sqlite3.connect("pinfra.db")
cur = conn.cursor()

print("=" * 80)
print("VERIFICACIÓN DE ESTADO DE REQUISICIONES EN BD")
print("=" * 80)

# Total de requisiciones
cur.execute("SELECT COUNT(*) FROM requisiciones")
total = cur.fetchone()[0]
print(f"\n[1] TOTAL DE REQUISICIONES: {total}")

# Contar por patrón de folio
print("\n[2] DISTRIBUCIÓN POR TIPO DE FOLIO:")
cur.execute(
    """
    SELECT 
        SUBSTR(numero, 1, 10) as patron,
        COUNT(*) as cantidad
    FROM requisiciones
    GROUP BY SUBSTR(numero, 1, 10)
    ORDER BY cantidad DESC
"""
)
for row in cur.fetchall():
    print(f"   {row[0]}: {row[1]} requisiciones")

# Mostrar algunos folios antiguos
print("\n[3] FOLIOS CON PATRÓN ANTIGUO (REQ-230126):")
cur.execute(
    """
    SELECT numero, fecha_solicitud 
    FROM requisiciones 
    WHERE numero LIKE 'REQ-230126%' 
    ORDER BY numero 
    LIMIT 5
"""
)
for row in cur.fetchall():
    print(f"   {row[0]} | {row[1]}")

# Mostrar algunos folios nuevos
print("\n[4] FOLIOS CON PATRÓN NUEVO (REQ-16, REQ-08, REQ-12, etc):")
cur.execute(
    """
    SELECT numero, fecha_solicitud 
    FROM requisiciones 
    WHERE numero LIKE 'REQ-16%' OR numero LIKE 'REQ-08%' OR numero LIKE 'REQ-12%'
    ORDER BY numero 
    LIMIT 10
"""
)
for row in cur.fetchall():
    print(f"   {row[0]} | {row[1]}")

# Verificar duplicados
print("\n[5] BÚSQUEDA DE DUPLICADOS (misma fecha y solicitante):")
cur.execute(
    """
    SELECT fecha_solicitud, COUNT(*) as duplicados
    FROM requisiciones
    GROUP BY fecha_solicitud
    HAVING COUNT(*) > 5
    ORDER BY duplicados DESC
    LIMIT 5
"""
)
result = cur.fetchall()
if result:
    for row in result:
        print(f"   Fecha {row[0]}: {row[1]} requisiciones")
else:
    print("   No hay problemas de duplicados detectados")

# Mostrar últimas requisiciones ordenadas por ID
print("\n[6] ÚLTIMAS 5 REQUISICIONES ORDENADAS POR ID:")
cur.execute(
    """
    SELECT id, numero, fecha_solicitud 
    FROM requisiciones 
    ORDER BY id DESC 
    LIMIT 5
"""
)
for row in cur.fetchall():
    print(f"   ID: {row[0]} | {row[1]} | {row[2]}")

conn.close()

print("\n" + "=" * 80)
