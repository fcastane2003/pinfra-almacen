import sqlite3
import os
import shutil
from datetime import datetime

SRC = "instance/almacen_pinfra.db"
if not os.path.exists(SRC):
    print("Instance DB not found:", SRC)
    raise SystemExit(1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
bkp = f"respaldos/almacen_pinfra_pre_apply_{stamp}.db"
shutil.copy2(SRC, bkp)
print("Backup created:", bkp)

stmts = [
    "ALTER TABLE requisiciones ADD COLUMN folio VARCHAR(50);",
    "UPDATE requisiciones SET folio = numero WHERE folio IS NULL;",
    "ALTER TABLE requisiciones ADD COLUMN fecha_creacion DATETIME;",
    "UPDATE requisiciones SET fecha_creacion = creado_en WHERE fecha_creacion IS NULL;",
    "ALTER TABLE ordenes_compra ADD COLUMN folio VARCHAR(50);",
    "UPDATE ordenes_compra SET folio = numero WHERE folio IS NULL;",
    "ALTER TABLE facturas ADD COLUMN folio VARCHAR(50);",
    "UPDATE facturas SET folio = numero_factura WHERE folio IS NULL;",
    "ALTER TABLE facturas ADD COLUMN fecha_emision DATETIME;",
    "ALTER TABLE facturas ADD COLUMN fecha_vencimiento DATETIME;",
    "UPDATE facturas SET fecha_emision = fecha_factura WHERE fecha_emision IS NULL;",
    "UPDATE facturas SET fecha_vencimiento = fecha_recepcion WHERE fecha_vencimiento IS NULL;",
    # Campos adicionales esperados por modelos/consultas
    "ALTER TABLE ordenes_compra ADD COLUMN monto_total NUMERIC(12,2);",
    "UPDATE ordenes_compra SET monto_total = total WHERE monto_total IS NULL;",
    "ALTER TABLE facturas ADD COLUMN monto_total NUMERIC(12,2);",
    "UPDATE facturas SET monto_total = total WHERE monto_total IS NULL;",
    "ALTER TABLE requisiciones ADD COLUMN descripcion VARCHAR(200);",
    "UPDATE requisiciones SET descripcion = '' WHERE descripcion IS NULL;",
    # Añadir FK simuladas/columnas de usuario/area esperadas por modelos
    "ALTER TABLE requisiciones ADD COLUMN usuario_id INTEGER;",
    "ALTER TABLE requisiciones ADD COLUMN area_id INTEGER;",
    "ALTER TABLE requisiciones ADD COLUMN usuario_aprobacion_id INTEGER;",
    "ALTER TABLE ordenes_compra ADD COLUMN usuario_id INTEGER;",
    "ALTER TABLE ordenes_compra ADD COLUMN area_id INTEGER;",
    "ALTER TABLE facturas ADD COLUMN estado_pago VARCHAR(50);",
    "UPDATE facturas SET estado_pago = 'Pendiente' WHERE estado_pago IS NULL;",
]

conn = sqlite3.connect(SRC)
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
print("Applied to instance DB; backup at", bkp)
