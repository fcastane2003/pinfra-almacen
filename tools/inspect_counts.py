import sqlite3
from pathlib import Path

DB_PATH = Path(
    r"C:\Users\francisco.castaneda\almacen-pinfra\respaldos\respaldo 19 de febrero\almacen_pinfra.db"
)
if not DB_PATH.exists():
    print(f"DB not found: {DB_PATH}")
    raise SystemExit(1)
conn = sqlite3.connect(str(DB_PATH))
cur = conn.cursor()
for (t,) in cur.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
).fetchall():
    try:
        cnt = cur.execute(f"SELECT COUNT(*) FROM '{t}'").fetchone()[0]
    except Exception as e:
        cnt = f"ERROR: {e}"
    print(f"{t}: {cnt}")
conn.close()
