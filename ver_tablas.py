import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
print("=== TABLAS DISPONIBLES ===")
for t in cursor.fetchall():
    print(t[0])
conn.close()
