#!/usr/bin/env python3
import sqlite3
import shutil
import os
import csv
from datetime import datetime

ROOT = os.getcwd()
SRC_DB = os.path.join(ROOT, "almacen_pinfra.db")
TS = datetime.now().strftime("%Y%m%d_%H%M%S")
DRY_DB_DIR = os.path.join(ROOT, "respaldos")
LOG_DIR = os.path.join(ROOT, "exported_data", "mappings")
os.makedirs(DRY_DB_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

DRY_DB = os.path.join(DRY_DB_DIR, f"almacen_pinfra_dryrun_{TS}.db")
SQL_LOG = os.path.join(LOG_DIR, f"dryrun_sql_log_{TS}.sql")
MAPPING_CSV = os.path.join(ROOT, "exported_data", "mappings", "field_mapping.csv")

if not os.path.exists(SRC_DB):
    print(f"Error: fuente DB no encontrada en {SRC_DB}")
    raise SystemExit(1)

shutil.copy2(SRC_DB, DRY_DB)
print(f"Copia creada: {DRY_DB}")

conn = sqlite3.connect(DRY_DB)
cur = conn.cursor()


# helper
def table_columns(table):
    try:
        cur.execute(f"PRAGMA table_info('{table}')")
        return [r[1] for r in cur.fetchall()]
    except Exception:
        return []


sql_statements = []
applied = []

# Read mapping CSV
if not os.path.exists(MAPPING_CSV):
    print(f"Mapping CSV no encontrado en {MAPPING_CSV}")
else:
    with open(MAPPING_CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            table = (row.get("table") or "").strip()
            column = (row.get("column") or "").strip()
            if not table or not column:
                continue
            cols = table_columns(table)
            if column in cols:
                # already exists
                continue
            # create column as REAL by default, but if column name suggests text, use TEXT
            coltype = "REAL"
            if any(k in column.lower() for k in ["codigo", "nombre", "descripcion"]):
                coltype = "TEXT"
            stmt = f"ALTER TABLE {table} ADD COLUMN {column} {coltype};"
            try:
                cur.execute(stmt)
                sql_statements.append(stmt)
                applied.append((table, column, coltype))
                print(f"Added column {table}.{column} as {coltype}")
            except Exception as e:
                print(f"Fallo al crear columna {table}.{column}: {e}")

# Special-case updates
# Fill requisiciones_detalle.precio_unitario from productos.costo_unitario if possible
if ("requisiciones_detalle", "precio_unitario", "REAL") in applied or (
    "requisiciones_detalle",
    "precio_unitario",
    "TEXT",
) in applied:
    try:
        update_stmt = (
            "UPDATE requisiciones_detalle SET precio_unitario = ("
            "SELECT p.costo_unitario FROM productos p WHERE p.id = requisiciones_detalle.producto_id) "
            "WHERE precio_unitario IS NULL;"
        )
        cur.execute(update_stmt)
        affected = cur.rowcount
        sql_statements.append(update_stmt)
        print(
            f"Actualizado requisiciones_detalle.precio_unitario desde productos.costo_unitario, filas afectadas: {affected}"
        )
    except Exception as e:
        print(f"Fallo al actualizar requisiciones_detalle.precio_unitario: {e}")

conn.commit()

# Summaries
with open(SQL_LOG, "w", encoding="utf-8") as lf:
    lf.write("-- Dry-run SQL log generated at " + TS + "\n")
    for s in sql_statements:
        lf.write(s + "\n")

print(f"SQL log escrito en {SQL_LOG}")

# Report counts and NULLs
print("\nResumen de tablas y columnas relevantes:")
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
for t in sorted(tables):
    try:
        cur.execute(f"SELECT COUNT(*) FROM {t}")
        total = cur.fetchone()[0]
    except Exception:
        total = "ERR"
    print(f" - {t}: {total} filas")

print("\nChequeo de columnas aplicadas:")
for table, column, coltype in applied:
    try:
        cur.execute(f"SELECT COUNT(*) FROM {table} WHERE {column} IS NOT NULL")
        nonnull = cur.fetchone()[0]
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        total = cur.fetchone()[0]
    except Exception as e:
        nonnull = f"ERR: {e}"
        total = "ERR"
    print(f" - {table}.{column} ({coltype}): {nonnull} no-nulos de {total}")

conn.close()
print("\nDry-run completo. Revisa los archivos:")
print(f" - DB copia: {DRY_DB}")
print(f" - SQL log: {SQL_LOG}")
print(
    "\nSi quieres, puedo ejecutar scripts de verificación adicionales contra la copia."
)
