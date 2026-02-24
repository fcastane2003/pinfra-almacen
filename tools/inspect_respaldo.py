import sqlite3
import json
import sys
from pathlib import Path

# Ruta al respaldo (no modifico nada)
DB_PATH = Path(
    r"C:\Users\francisco.castaneda\almacen-pinfra\respaldos\respaldo 19 de febrero\almacen_pinfra.db"
)
if not DB_PATH.exists():
    print(json.dumps({"error": f"DB not found: {DB_PATH}"}, ensure_ascii=False))
    sys.exit(1)

conn = sqlite3.connect(str(DB_PATH))
cur = conn.cursor()

tables = [
    r[0]
    for r in cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    ).fetchall()
]
output = {}
for t in tables:
    try:
        cols = [c[1] for c in cur.execute(f"PRAGMA table_info('{t}')").fetchall()]
    except Exception as e:
        cols = str(e)
    try:
        cnt = cur.execute(f"SELECT COUNT(*) FROM '{t}'").fetchone()[0]
    except Exception as e:
        cnt = str(e)
    try:
        sample = cur.execute(f"SELECT * FROM '{t}' LIMIT 10").fetchall()
    except Exception as e:
        sample = str(e)
    output[t] = {"count": cnt, "columns": cols, "sample": sample}

conn.close()
print(json.dumps(output, ensure_ascii=False, indent=2))
