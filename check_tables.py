import sqlite3

conn = sqlite3.connect("pinfra.db")
tables = [
    row[0]
    for row in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
]
print("TABLAS ENCONTRADAS:")
for t in sorted(tables):
    print(f"  - {t}")

# Verificar si existe requisiciones
if "requisiciones" in tables:
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM requisiciones")
    count = cur.fetchone()[0]
    print(f"\nTotal de requisiciones: {count}")
else:
    print("\n⚠️ La tabla 'requisiciones' NO EXISTE")

conn.close()
