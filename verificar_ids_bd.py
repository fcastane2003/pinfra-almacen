import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Últimos 10 registros (DESC)
cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id DESC LIMIT 10")
print("ÚLTIMOS 10 (DESC por ID):")
print("=" * 50)
for row in cursor.fetchall():
    print(f"ID {row[0]:3d} → {row[1]}")

print("\n")

# Primeros 10 registros (ASC)
cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id ASC LIMIT 10")
print("PRIMEROS 10 (ASC por ID):")
print("=" * 50)
for row in cursor.fetchall():
    print(f"ID {row[0]:3d} → {row[1]}")

conn.close()
