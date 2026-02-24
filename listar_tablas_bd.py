import sqlite3

conn = sqlite3.connect("instance/almacen.db")
cursor = conn.cursor()

# Listar todas las tablas
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print("Tablas en la BD:")
for table in tables:
    print(f"  {table[0]}")
    # Listar columnas de cada tabla
    cursor.execute(f"PRAGMA table_info([{table[0]}])")
    cols = cursor.fetchall()
    for col in cols[:3]:  # Primeras 3 columnas
        print(f"    - {col[1]}")
    if len(cols) > 3:
        print(f"    ... y {len(cols)-3} columnas más")

conn.close()
