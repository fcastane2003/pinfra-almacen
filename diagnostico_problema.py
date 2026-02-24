import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 100)
print("DIAGNÓSTICO: ¿QUÉ ESTÁ MAL?")
print("=" * 100)

# Ver el estado actual
cursor.execute(
    """
SELECT 
    SUBSTR(fecha_solicitud, 1, 4) as año,
    COUNT(*) as cantidad
FROM requisiciones
GROUP BY año
ORDER BY año
"""
)

print("\n📋 ESTADO ACTUAL POR AÑO:")
print("-" * 100)
for año, cant in cursor.fetchall():
    print(f"Año {año}: {cant} requisiciones")

print("\n" + "=" * 100)
print("EL PROBLEMA:")
print("=" * 100)
print(
    """
❌ Las requisiciones de 2026 (IDs 107-129) tienen:
   - Fechas de solicitud en 2025 (24/11/25, 28/11/25, 01/12/25... 16/12/25)
   - Números con formato 2025 (REQ-241125-001, REQ-281125-003, etc.)

✅ Lo que DEBERÍA ser:
   - Fechas de solicitud en 2026 (07/01/26 a 21/01/26)
   - Números con formato 2026 (REQ-070126-001 a REQ-210126-023)
"""
)

print("=" * 100)
print("MUESTRAS ACTUALES DE 2026:")
print("=" * 100)

cursor.execute(
    """
SELECT id, numero, fecha_solicitud
FROM requisiciones
WHERE id BETWEEN 107 AND 129
ORDER BY id
LIMIT 5
"""
)

print(f"\n{'ID':<5} | {'NÚMERO':<25} | {'FECHA':<12}")
print("-" * 50)
for id_req, num, fecha in cursor.fetchall():
    fecha_fmt = fecha.split()[0]
    print(f"{id_req:<5} | {num:<25} | {fecha_fmt:<12}")

print("\n... (y 18 más)")

conn.close()
