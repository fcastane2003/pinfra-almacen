import sqlite3
import os

DB = "respaldos/almacen_pinfra_dryrun_20260224_122009.db"
if not os.path.exists(DB):
    print("Dry-run DB not found:", DB)
    raise SystemExit(1)

stmts = [
    # Requisiciones: crear columna folio y fecha_creacion desde numero/creado_en
    "ALTER TABLE requisiciones ADD COLUMN folio VARCHAR(50);",
    "UPDATE requisiciones SET folio = numero WHERE folio IS NULL;",
    "ALTER TABLE requisiciones ADD COLUMN fecha_creacion DATETIME;",
    "UPDATE requisiciones SET fecha_creacion = creado_en WHERE fecha_creacion IS NULL;",
    # Ordenes_compra: añadir folio si falta (numero -> folio)
    "ALTER TABLE ordenes_compra ADD COLUMN folio VARCHAR(50);",
    "UPDATE ordenes_compra SET folio = numero WHERE folio IS NULL;",
    # Facturas: añadir folio y mapear fechas
    "ALTER TABLE facturas ADD COLUMN folio VARCHAR(50);",
    "UPDATE facturas SET folio = numero_factura WHERE folio IS NULL;",
    "ALTER TABLE facturas ADD COLUMN fecha_emision DATETIME;",
    "ALTER TABLE facturas ADD COLUMN fecha_vencimiento DATETIME;",
    "UPDATE facturas SET fecha_emision = fecha_factura WHERE fecha_emision IS NULL;",
    "UPDATE facturas SET fecha_vencimiento = fecha_recepcion WHERE fecha_vencimiento IS NULL;",
]

conn = sqlite3.connect(DB)
c = conn.cursor()
for s in stmts:
    try:
        print("RUN:", s)
        c.execute(s)
        conn.commit()
    except Exception as e:
        print("SKIP/ERR:", e)

print("Done. PRAGMA table_info for affected tables:")
for t in ["requisiciones", "ordenes_compra", "facturas"]:
    print("\nTABLE", t)
    for col in c.execute(f"PRAGMA table_info({t})").fetchall():
        print(" ", col)

conn.close()
