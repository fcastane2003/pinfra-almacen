#!/usr/bin/env python3
import sqlite3
import glob
import os
import csv
from datetime import datetime

ROOT = os.getcwd()
DRY_DIR = os.path.join(ROOT, "respaldos")
OUT_DIR = os.path.join(ROOT, "exported_data", "mappings")
DETAILS_DIR = os.path.join(OUT_DIR, "discrepancies_details")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(DETAILS_DIR, exist_ok=True)


def latest_dryrun():
    files = glob.glob(os.path.join(DRY_DIR, "almacen_pinfra_dryrun_*.db"))
    if not files:
        return None
    return max(files, key=os.path.getmtime)


DB = latest_dryrun()
if not DB:
    print("No dry-run DB found in", DRY_DIR)
    raise SystemExit(1)

print("Using DB:", DB)
conn = sqlite3.connect(DB)
cur = conn.cursor()

# aggregate totals per product
query = """
SELECT p.id, p.sku, p.nombre,
    IFNULL((SELECT SUM(rd.cantidad_entregada) FROM requisiciones_detalle rd WHERE rd.producto_id = p.id),0) as total_requisiciones,
    IFNULL((SELECT SUM(m.cantidad) FROM movimientos_inventario m WHERE m.producto_id = p.id),0) as total_movimientos
FROM productos p
"""
cur.execute(query)
rows = cur.fetchall()

records = []
for r in rows:
    pid, sku, nombre, tot_req, tot_mov = r
    tot_req = tot_req or 0
    tot_mov = tot_mov or 0
    diff = tot_req - tot_mov
    records.append((abs(diff), pid, sku, nombre, tot_req, tot_mov, diff))

# sort by absolute diff desc
records.sort(reverse=True, key=lambda x: x[0])

TS = datetime.now().strftime("%Y%m%d_%H%M%S")
SUMMARY_CSV = os.path.join(OUT_DIR, f"discrepancies_report_{TS}.csv")

with open(SUMMARY_CSV, "w", newline="", encoding="utf-8") as sf:
    writer = csv.writer(sf)
    writer.writerow(
        [
            "rank",
            "product_id",
            "sku",
            "nombre",
            "total_requisiciones",
            "total_movimientos",
            "diff",
            "abs_diff",
        ]
    )
    for idx, rec in enumerate(records, 1):
        absdiff, pid, sku, nombre, tot_req, tot_mov, diff = rec
        writer.writerow([idx, pid, sku, nombre, tot_req, tot_mov, diff, absdiff])

print("Wrote summary CSV:", SUMMARY_CSV)

# generate details for top N with abs diff > 0
TOP_N = 20
count = 0
for absdiff, pid, sku, nombre, tot_req, tot_mov, diff in records:
    if absdiff <= 0:
        break
    count += 1
    if count > TOP_N:
        break
    safe_sku = (sku or f"PID{pid}").replace("/", "_").replace(" ", "_")[:50]
    base = f"{pid}_{safe_sku}_{absdiff}"
    rd_file = os.path.join(DETAILS_DIR, f"{base}_requisiciones.csv")
    mv_file = os.path.join(DETAILS_DIR, f"{base}_movimientos.csv")

    # fetch requisiciones_detalle rows
    try:
        cur.execute(
            """SELECT id, requisicion_id, producto_id, cantidad_entregada, precio_unitario FROM requisiciones_detalle WHERE producto_id = ? ORDER BY id""",
            (pid,),
        )
        rds = cur.fetchall()
    except Exception as e:
        rds = []
    # write
    with open(rd_file, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "id",
                "requisicion_id",
                "producto_id",
                "cantidad_entregada",
                "precio_unitario",
            ]
        )
        for row in rds:
            w.writerow(row)

    # fetch movimientos_inventario rows
    try:
        cur.execute(
            """SELECT id, tipo, producto_id, cantidad, creado_en, usuario_id FROM movimientos_inventario WHERE producto_id = ? ORDER BY id""",
            (pid,),
        )
        mvs = cur.fetchall()
    except Exception as e:
        mvs = []
    with open(mv_file, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "tipo", "producto_id", "cantidad", "creado_en", "usuario_id"])
        for row in mvs:
            w.writerow(row)

    print(f"Wrote details for product {pid} (abs diff={absdiff}): {rd_file}, {mv_file}")

conn.close()
print("\nInvestigation complete. Summary:", SUMMARY_CSV)
print("Details directory:", DETAILS_DIR)
