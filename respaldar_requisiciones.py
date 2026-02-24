import sqlite3
import csv

conn = sqlite3.connect("almacen_pinfra.db")
cursor = conn.cursor()
cursor.execute("SELECT * FROM requisiciones")
rows = cursor.fetchall()
with open(
    "respaldo_requisiciones_20260219.csv", "w", newline="", encoding="utf-8"
) as f:
    writer = csv.writer(f)
    writer.writerow([desc[0] for desc in cursor.description])
    writer.writerows(rows)
conn.close()
print("Respaldo de requisiciones generado.")
