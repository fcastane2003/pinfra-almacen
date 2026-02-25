import sqlite3
import sys

DB = "instance/almacen_pinfra.db"
REV = "20260225_add_requisicion_detalle_cols"
conn = sqlite3.connect(DB)
cur = conn.cursor()
# check columns
cur.execute("PRAGMA table_info('requisicion_detalles')")
cols = [r[1] for r in cur.fetchall()]
print("requisicion_detalles columns:", cols)
needed = ["cantidad_entregada", "lotes_utilizados"]
missing = [c for c in needed if c not in cols]
if missing:
    print("ERROR: faltan columnas en la tabla requisicion_detalles:", missing)
    sys.exit(2)
# ensure alembic_version table
cur.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name='alembic_version'"
)
if not cur.fetchone():
    print("Creando tabla alembic_version y marcando revision", REV)
    cur.execute("CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL)")
    cur.execute("INSERT INTO alembic_version (version_num) VALUES (?)", (REV,))
    conn.commit()
    print("Hecho")
else:
    cur.execute("SELECT version_num FROM alembic_version")
    row = cur.fetchone()
    if row and row[0] == REV:
        print("La revision ya está marcada en la BD:", REV)
    else:
        print("Actualizando alembic_version de", row[0] if row else None, "a", REV)
        cur.execute("UPDATE alembic_version SET version_num = ?", (REV,))
        conn.commit()
        print("Hecho")
conn.close()
