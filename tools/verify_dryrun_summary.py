#!/usr/bin/env python3
import sqlite3
import os
import glob
from datetime import datetime

ROOT = os.getcwd()
DRY_DIR = os.path.join(ROOT, "respaldos")


def latest_dryrun():
    files = glob.glob(os.path.join(DRY_DIR, "almacen_pinfra_dryrun_*.db"))
    if not files:
        return None
    return max(files, key=os.path.getmtime)


db_path = latest_dryrun()
if not db_path:
    print("No se encontró copia dry-run en respaldas/")
    raise SystemExit(1)

print("Usando DB:", db_path)
conn = sqlite3.connect(db_path)
cur = conn.cursor()

checks = [
    ("productos", "SELECT COUNT(*) FROM productos"),
    ("requisiciones", "SELECT COUNT(*) FROM requisiciones"),
    ("requisiciones_detalle", "SELECT COUNT(*) FROM requisiciones_detalle"),
    (
        "requisiciones_detalle_precio_notnull",
        "SELECT COUNT(*) FROM requisiciones_detalle WHERE precio_unitario IS NOT NULL",
    ),
    ("ordenes_compra", "SELECT COUNT(*) FROM ordenes_compra"),
    ("ordenes_compra_detalle", "SELECT COUNT(*) FROM ordenes_compra_detalle"),
    ("facturas", "SELECT COUNT(*) FROM facturas"),
    ("facturas_detalle", "SELECT COUNT(*) FROM facturas_detalle"),
]

for name, q in checks:
    try:
        cur.execute(q)
        v = cur.fetchone()[0]
    except Exception as e:
        v = f"ERR: {e}"
    print(f"{name}: {v}")

print("\nMuestra de requisiciones_detalle (primeras 5) con precio_unitario:")
try:
    cur.execute(
        """SELECT rd.id, rd.requisicion_id, rd.producto_id, rd.cantidad_entregada, rd.precio_unitario, p.nombre FROM requisiciones_detalle rd LEFT JOIN productos p ON p.id = rd.producto_id LIMIT 5"""
    )
    for r in cur.fetchall():
        print(r)
except Exception as e:
    print("Error mostrando muestra requisiciones_detalle:", e)

print("\nMuestra de productos (primeros 5):")
try:
    cur.execute(
        "SELECT id, sku, nombre, stock_actual, costo_unitario FROM productos LIMIT 5"
    )
    for r in cur.fetchall():
        print(r)
except Exception as e:
    print("Error mostrando productos:", e)

conn.close()
print("\nVerificación rápida completada:", datetime.now())
