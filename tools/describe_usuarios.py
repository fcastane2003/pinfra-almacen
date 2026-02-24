import sqlite3

conn = sqlite3.connect("almacen_pinfra.db")
cur = conn.cursor()
cur.execute("PRAGMA table_info('usuarios')")
cols = cur.fetchall()
for c in cols:
    print(c)
conn.close()
