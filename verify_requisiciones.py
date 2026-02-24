import sqlite3

conn = sqlite3.connect("almacen_pinfra.db")
c = conn.cursor()

# Total
c.execute("SELECT COUNT(*) FROM requisiciones")
total = c.fetchone()[0]
print(f"Total requisiciones: {total}")

# Por patrón
c.execute(
    "SELECT SUBSTR(numero, 1, 10), COUNT(*) FROM requisiciones GROUP BY SUBSTR(numero, 1, 10) ORDER BY COUNT(*) DESC"
)
print("\nPor patrón de folio:")
for patron, count in c.fetchall():
    print(f"  {patron}: {count}")

# Últimos 5 folios
c.execute("SELECT numero, fecha_solicitud FROM requisiciones ORDER BY id DESC LIMIT 5")
print("\nÚltimos 5 folios:")
for numero, fecha in c.fetchall():
    print(f"  {numero} | {fecha}")

conn.close()
