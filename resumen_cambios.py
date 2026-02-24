import sqlite3
from datetime import datetime

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("\n" + "=" * 100)
print("📊 RESUMEN DE CAMBIOS APLICADOS")
print("=" * 100 + "\n")

# Requisiciones por año
cursor.execute(
    """
SELECT SUBSTR(fecha_solicitud, 1, 4) as año, COUNT(*) as total
FROM requisiciones
GROUP BY año
ORDER BY año
"""
)

print("📅 REQUISICIONES POR AÑO:")
print("-" * 50)
for año, total in cursor.fetchall():
    print(f"   {año}: {total} requisiciones")

# Muestra de 2026
print("\n📋 DETALLES DE 2026 (23 requisiciones):")
print("-" * 100)
cursor.execute(
    """
SELECT id, numero, fecha_solicitud
FROM requisiciones
WHERE id BETWEEN 107 AND 129
ORDER BY id
"""
)

print(f"{'ID':<6} | {'NÚMERO':<26} | {'FECHA':<12}")
print("-" * 100)

for id_req, num, fecha in cursor.fetchall():
    fecha_fmt = fecha.split()[0]
    print(f"{id_req:<6} | {num:<26} | {fecha_fmt:<12}")

# Estadísticas finales
print("\n" + "=" * 100)
print("✅ ESTADÍSTICAS FINALES")
print("=" * 100)

cursor.execute(
    "SELECT COUNT(*) FROM requisiciones WHERE SUBSTR(fecha_solicitud, 1, 4) = '2025'"
)
count_2025 = cursor.fetchone()[0]

cursor.execute(
    "SELECT COUNT(*) FROM requisiciones WHERE SUBSTR(fecha_solicitud, 1, 4) = '2026'"
)
count_2026 = cursor.fetchone()[0]

print(f"\n   Total de requisiciones: {count_2025 + count_2026}")
print(f"   ├─ 2025: {count_2025} requisiciones")
print(f"   └─ 2026: {count_2026} requisiciones\n")

conn.close()
