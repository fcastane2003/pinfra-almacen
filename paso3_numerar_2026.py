import sqlite3
from datetime import datetime

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("PASO 3: ASIGNAR NÚMEROS A REQUISICIONES DE 2026")
print("=" * 80)

# Verificar máximo NNN de 2025
cursor.execute(
    """
SELECT numero
FROM requisiciones
WHERE id BETWEEN 1 AND 106
ORDER BY numero DESC
LIMIT 1
"""
)

ultimo_2025 = cursor.fetchone()
if ultimo_2025:
    numero_str = ultimo_2025[0]
    nnn = int(numero_str.split("-")[-1])
    print(f"\n✓ Última requisición de 2025: {numero_str}")
    print(f"✓ Último NNN en 2025: {nnn}")
    print(f"✓ Siguiente NNN para 2026: {nnn + 1}")
else:
    nnn = 0
    print("\n⚠ No se encontraron requisiciones de 2025")

# Mostrar las 23 de 2026
print(f"\n{'='*80}")
print("REQUISICIONES DE 2026 (IDs 107-129) - SIN NUMERAR AÚN")
print("=" * 80)

cursor.execute(
    """
SELECT id, numero, fecha_solicitud
FROM requisiciones
WHERE id BETWEEN 107 AND 129
ORDER BY fecha_solicitud, id
"""
)

print(f"\n{'ID':<5} | {'ACTUAL':<20} | {'FECHA':<12} | {'NUEVO (PROPUESTO)':<25}")
print("-" * 80)

next_nnn = nnn + 1
for row in cursor.fetchall():
    id_req = row[0]
    fecha_str = row[2].split()[0]  # 2025-11-24

    # Parsear fecha y convertir a AAMMAA
    fecha_obj = datetime.strptime(fecha_str, "%Y-%m-%d")
    aammaa = fecha_obj.strftime("%d%m%y")

    nuevo_numero = f"REQ-{aammaa}-{next_nnn:03d}"
    print(f"{id_req:<5} | {row[1]:<20} | {fecha_str:<12} | {nuevo_numero:<25}")
    next_nnn += 1

print(f"\n{'='*80}")
print("¿DESEAS APLICAR ESTOS CAMBIOS? (S/N)")
print("=" * 80)

conn.close()
