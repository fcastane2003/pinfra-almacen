import sqlite3, os

conn = sqlite3.connect(os.path.join("instance", "almacen_pinfra.db"))
c = conn.cursor()

c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [r[0] for r in c.fetchall()]

for t in tables:
    c.execute(f"PRAGMA table_info({t})")
    cols = c.fetchall()
    c.execute(f"SELECT COUNT(*) FROM {t}")
    cnt = c.fetchone()[0]
    print(f"\n=== {t} ({cnt} registros) ===")
    for col in cols:
        print(f"  {col[1]} ({col[2]})")

conn.close()
