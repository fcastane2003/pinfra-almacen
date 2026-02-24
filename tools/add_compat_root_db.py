import sqlite3
import shutil
import os
from datetime import datetime

SRC = "almacen_pinfra.db"
if not os.path.exists(SRC):
    print("Root DB not found:", SRC)
    raise SystemExit(1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
bkp = f"respaldos/almacen_pinfra_root_pre_addcols_{stamp}.db"
shutil.copy2(SRC, bkp)
print("Backup created:", bkp)

conn = sqlite3.connect(SRC)
c = conn.cursor()
stmts = [
    "ALTER TABLE entregas ADD COLUMN cantidad NUMERIC(10,2);",
    "UPDATE entregas SET cantidad = 0 WHERE cantidad IS NULL;",
]
for s in stmts:
    try:
        print("RUN:", s)
        c.execute(s)
        conn.commit()
    except Exception as e:
        print("SKIP/ERR:", e)

print("Done. PRAGMA table_info(entregas):")
for col in c.execute("PRAGMA table_info(entregas)").fetchall():
    print(" ", col)

conn.close()
print("Applied compatibility columns to root DB; backup at", bkp)
