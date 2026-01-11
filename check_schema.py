import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Obtener estructura de tabla usuarios
cursor.execute("PRAGMA table_info(usuarios)")
columns = cursor.fetchall()

print("COLUMNAS EN TABLA 'usuarios':")
for col in columns:
    print(f"  {col[1]}: {col[2]}")

conn.close()
