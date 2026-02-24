import sqlite3
from datetime import datetime, timedelta

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 100)
print("PASO 1: REDISTRIBUIR FECHAS (2025 → 2026) Y REASIGNAR NÚMEROS")
print("=" * 100)

# Calcular fechas distribuidas de 07/01/26 a 21/01/26 para 23 requisiciones
start_date = datetime(2026, 1, 7)
end_date = datetime(2026, 1, 21)
total_reqs = 23
total_days = (end_date - start_date).days + 1

# Generar fechas distribuidas
fechas_nuevas = []
for i in range(total_reqs):
    # Distribuir proporcionalmente
    day_offset = (i * (total_days - 1)) // (total_reqs - 1) if total_reqs > 1 else 0
    fecha = start_date + timedelta(days=day_offset)
    fechas_nuevas.append((i + 107, fecha.strftime("%Y-%m-%d 00:00:00")))

# Mostrar la redistribución propuesta
print("\n📅 FECHAS PROPUESTAS PARA 2026:")
print("-" * 100)
print(f"{'ID':<5} | {'FECHA NUEVA':<20} | {'NÚMERO NUEVO':<25}")
print("-" * 100)

for id_req, fecha in fechas_nuevas:
    fecha_obj = datetime.strptime(fecha, "%Y-%m-%d %H:%M:%S")
    aammaa = fecha_obj.strftime("%d%m%y")
    seq = id_req - 106
    numero = f"REQ-{aammaa}-{seq:03d}"
    print(f"{id_req:<5} | {fecha[:10]:<20} | {numero:<25}")

print("\n" + "=" * 100)
response = input("¿Aplicar estos cambios? (S/N): ").strip().upper()

if response == "S":
    print("\n▶ FASE 1: Convertir a temporales...")
    try:
        for id_req in range(107, 130):
            cursor.execute(
                "UPDATE requisiciones SET numero = ?, fecha_solicitud = ? WHERE id = ?",
                (f"TEMP-{id_req}", f"2026-01-{id_req%31+1:02d} 00:00:00", id_req),
            )
        conn.commit()
        print("✓ Temporales asignados")

        print("\n▶ FASE 2: Asignar nuevas fechas y números...")
        for id_req, fecha in fechas_nuevas:
            fecha_obj = datetime.strptime(fecha, "%Y-%m-%d %H:%M:%S")
            aammaa = fecha_obj.strftime("%d%m%y")
            seq = id_req - 106
            numero = f"REQ-{aammaa}-{seq:03d}"

            cursor.execute(
                "UPDATE requisiciones SET numero = ?, fecha_solicitud = ? WHERE id = ?",
                (numero, fecha, id_req),
            )
        conn.commit()
        print("✓ Números y fechas finales asignados")

        print("\n▶ FASE 3: Verificación final...")
        print("-" * 100)
        cursor.execute(
            """
        SELECT id, numero, fecha_solicitud
        FROM requisiciones
        WHERE id BETWEEN 107 AND 129
        ORDER BY id
        """
        )

        print(f"{'ID':<5} | {'NÚMERO':<25} | {'FECHA':<12}")
        print("-" * 100)

        for id_req, num, fecha in cursor.fetchall():
            fecha_fmt = fecha.split()[0]
            print(f"{id_req:<5} | {num:<25} | {fecha_fmt:<12}")

        print("\n" + "=" * 100)
        print("✅ CONVERSIÓN COMPLETADA EXITOSAMENTE")
        print("=" * 100)
        print(f"\nRESULTADO:")
        print(f"  ✓ Primera requisición: REQ-070126-001 (07/01/26)")
        print(f"  ✓ Última requisición: REQ-210126-023 (21/01/26)")
        print(f"  ✓ Total: 23 requisiciones convertidas a 2026")

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        conn.rollback()
else:
    print("❌ Operación cancelada")

conn.close()
