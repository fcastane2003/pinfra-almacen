#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sqlite3

conn = sqlite3.connect("pinfra.db")
cur = conn.cursor()

# Verificar folios que comienzan con REQ-16 (diciembre 16)
cur.execute(
    "SELECT numero, fecha_solicitud FROM requisiciones WHERE numero LIKE 'REQ-16%' ORDER BY numero LIMIT 10"
)
print("FOLIOS CON REQ-16 (diciembre 16):")
print("=" * 60)
for row in cur.fetchall():
    print(f"{row[0]} | {row[1]}")

print("\n")

# Verificar alguns otros folios corregidos
cur.execute(
    "SELECT numero, fecha_solicitud FROM requisiciones WHERE numero LIKE 'REQ-08%' OR numero LIKE 'REQ-12%' ORDER BY numero LIMIT 5"
)
print("OTROS FOLIOS CORREGIDOS:")
print("=" * 60)
for row in cur.fetchall():
    print(f"{row[0]} | {row[1]}")

conn.close()
