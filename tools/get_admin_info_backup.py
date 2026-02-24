import sqlite3, os

DB = r"respaldos\respaldo 19 de febrero\almacen_pinfra.db"
if not os.path.exists(DB):
    print("DB not found", DB)
    raise SystemExit(1)
conn = sqlite3.connect(DB)
cur = conn.cursor()
cur.execute(
    "SELECT id,username,password_hash,intentos_fallidos,bloqueado_hasta,ultimo_login FROM usuarios WHERE username='admin'"
)
row = cur.fetchone()
print(row)
conn.close()
