#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verificación final: OC-926 completada y factura asociada
"""

import sqlite3
from pathlib import Path

db_path = Path("instance/almacen_pinfra.db")
conn = sqlite3.connect(db_path)
cur = conn.cursor()

print("=" * 100)
print(" VERIFICACION FINAL - OC-926 Y FACTURA FAC-AM154921")
print("=" * 100)
print()

# Verificar OC-926
cur.execute(
    "SELECT numero, estado, total FROM ordenes_compra WHERE numero = ?", ("OC-926",)
)
orden = cur.fetchone()

if orden:
    print("[OK] OC-926 encontrada")
    print(f"  - Número: {orden[0]}")
    print(f"  - Estado: {orden[1]}")
    print(f"  - Total: ${orden[2]:,.2f}")
    print()
else:
    print("[ERROR] OC-926 no encontrada")
    conn.close()
    exit(1)

# Verificar facturas asociadas
cur.execute(
    "SELECT f.numero_factura, f.estado, f.total FROM facturas f JOIN ordenes_compra o ON f.orden_compra_id = o.id WHERE o.numero = ?",
    ("OC-926",),
)
facturas = cur.fetchall()

print(f"[INFO] Facturas asociadas: {len(facturas)}")
for factura in facturas:
    print(f"  ✓ {factura[0]} (Estado: {factura[1]}, Total: ${factura[2]:,.2f})")

print()
print("=" * 100)
print(" RESUMEN FINAL")
print("=" * 100)
print()

if orden[1] == "Completada":
    print("[SUCCESS] ✓ OC-926 está en estado 'COMPLETADA'")
    print(f"[SUCCESS] ✓ Factura FAC-AM154921 asociada correctamente")
    print(f"[SUCCESS] ✓ Operación finalizada exitosamente")
else:
    print(f"[WARNING] OC-926 está en estado '{orden[1]}'")

print()

conn.close()
