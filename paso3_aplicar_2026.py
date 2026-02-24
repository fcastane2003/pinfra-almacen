import sqlite3
from datetime import datetime

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("PASO 3: ASIGNAR NÚMEROS A REQUISICIONES DE 2026")
print("Usando fechas REALES de solicitud + NNN secuencial (001-023)")
print("=" * 80)

# Obtener las 23 requisiciones de 2026 ordenadas por fecha
cursor.execute(
    """
SELECT id, numero, fecha_solicitud
FROM requisiciones
WHERE id BETWEEN 107 AND 129
ORDER BY fecha_solicitud, id
"""
)

requisiciones_2026 = cursor.fetchall()

print(f"\n{'ID':<5} | {'ACTUAL':<20} | {'FECHA REAL':<12} | {'NUEVO NÚMERO':<25}")
print("-" * 80)

# Preparar actualizaciones
actualizaciones = []
nnn = 1

for id_req, numero_actual, fecha_str in requisiciones_2026:
    fecha_obj = datetime.strptime(fecha_str.split()[0], "%Y-%m-%d")
    aammaa = fecha_obj.strftime("%d%m%y")
    nuevo_numero = f"REQ-{aammaa}-{nnn:03d}"

    print(
        f"{id_req:<5} | {numero_actual:<20} | {fecha_str.split()[0]:<12} | {nuevo_numero:<25}"
    )

    actualizaciones.append((nuevo_numero, id_req))
    nnn += 1

print(f"\n{'='*80}")
print("Proceediendo con la actualización...")
print("=" * 80)

# Actualizar en DB
try:
    # Cambiar a temporales primero para evitar UNIQUE constraint
    print("\n▶ FASE 1: Convertir a números temporales...")
    for id_req in range(107, 130):
        cursor.execute(
            "UPDATE requisiciones SET numero = ? WHERE id = ?",
            (f"TEMP-{id_req}", id_req),
        )
    conn.commit()
    print("✓ Números temporales asignados")

    # Asignar números finales
    print("▶ FASE 2: Asignar números finales...")
    for nuevo_numero, id_req in actualizaciones:
        cursor.execute(
            "UPDATE requisiciones SET numero = ? WHERE id = ?", (nuevo_numero, id_req)
        )
    conn.commit()
    print("✓ Números finales asignados")

    # Verificar resultado
    print("\n▶ VERIFICACIÓN FINAL:")
    print("-" * 80)

    cursor.execute(
        """
    SELECT id, numero, fecha_solicitud
    FROM requisiciones
    WHERE id BETWEEN 107 AND 129
    ORDER BY id
    """
    )

    print(f"{'ID':<5} | {'NÚMERO':<25} | {'FECHA':<12}")
    print("-" * 80)

    for row in cursor.fetchall():
        fecha = row[2].split()[0] if row[2] else "N/A"
        print(f"{row[0]:<5} | {row[1]:<25} | {fecha:<12}")

    print("\n" + "=" * 80)
    print("✅ ACTUALIZACIÓN COMPLETADA EXITOSAMENTE")
    print("=" * 80)
    print(f"Total de requisiciones de 2026 actualizadas: 23")
    print(f"Rango de números: REQ-241125-001 a REQ-161225-023")

except Exception as e:
    print(f"❌ Error durante la actualización: {str(e)}")
    conn.rollback()

conn.close()
