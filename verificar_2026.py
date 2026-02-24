import sqlite3
from datetime import datetime

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("REQUISICIONES DE 2026 (IDs 107-129)")
print("=" * 80)

cursor.execute(
    """
SELECT id, numero, fecha_solicitud
FROM requisiciones
WHERE id BETWEEN 107 AND 129
ORDER BY id
"""
)

print(f"{'ID':<5} | {'NÚMERO':<20} | {'FECHA':<12}")
print("-" * 50)

for row in cursor.fetchall():
    fecha = row[2].split()[0] if row[2] else "N/A"
    print(f"{row[0]:<5} | {row[1]:<20} | {fecha:<12}")

print()
print("PREGUNTA:")
print("¿Deseas convertir todos estos números de 2026 a:")
print("REQ-070126-001, REQ-070126-002, ..., REQ-070126-023?")
print()

conn.close()
