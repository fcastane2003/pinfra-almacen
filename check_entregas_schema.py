import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(entregas)")
columns = cursor.fetchall()
print("Columnas en tabla entregas:")
for col in columns:
    print(f"  - {col[1]} ({col[2]})")
conn.close()
