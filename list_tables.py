import sqlite3

conn = sqlite3.connect(r"c:\Users\francisco.castaneda\almacen-pinfra\almacen_pinfra.db")
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("Tablas:")
for table in tables:
    if "trazabilidad" in table[0].lower() or "lote" in table[0].lower():
        print(f"  {table[0]}")

conn.close()
