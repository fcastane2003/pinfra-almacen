import sqlite3
import csv
from pathlib import Path

DB_PATH = Path(
    r"C:\Users\francisco.castaneda\almacen-pinfra\respaldos\respaldo 19 de febrero\almacen_pinfra.db"
)
OUT_DIR = Path(
    r"c:\Users\francisco.castaneda\almacen-pinfra\exported_data\respaldo_19_feb"
)
OUT_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(str(DB_PATH))
cur = conn.cursor()

tables = [
    r[0]
    for r in cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    ).fetchall()
]
for t in tables:
    try:
        cols = [c[1] for c in cur.execute(f"PRAGMA table_info('{t}')").fetchall()]
    except Exception:
        cols = []
    try:
        rows = cur.execute(f"SELECT * FROM '{t}'").fetchall()
    except Exception as e:
        print(f"Skipping {t}: {e}")
        continue
    if not rows:
        continue
    out_file = OUT_DIR / f"{t}.csv"
    with out_file.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if cols:
            writer.writerow(cols)
        for r in rows:
            writer.writerow([str(x) if x is not None else "" for x in r])
    print(f"Exported {t}: {len(rows)} rows -> {out_file}")

conn.close()
print("Export complete")
