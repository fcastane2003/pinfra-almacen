import sqlite3, os

DB = "almacen_pinfra.db"
if not os.path.exists(DB):
    print("DB not found", DB)
    raise SystemExit(1)
conn = sqlite3.connect(DB)
cur = conn.cursor()
cur.execute("SELECT id, username, email, activo FROM usuarios ORDER BY id LIMIT 200")
rows = cur.fetchall()
for r in rows:
    print(r)
conn.close()
