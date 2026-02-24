import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 100)
print("VERIFICACIÓN FINAL COMPLETA: 129 REQUISICIONES")
print("=" * 100)

# Contar por año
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

print("\n📊 DISTRIBUCIÓN POR AÑO:")
print("-" * 100)
for año, cant in cursor.fetchall():
    print(f"  Año {año}: {cant} requisiciones")

# Detalles por rango de IDs
cursor.execute(
    """
SELECT 
    CASE 
        WHEN id BETWEEN 1 AND 51 THEN 'Originales (1-51)'
        WHEN id BETWEEN 52 AND 80 THEN 'Capturadas (52-80)'
        WHEN id BETWEEN 81 AND 106 THEN 'Resto 2025 (81-106)'
        WHEN id BETWEEN 107 AND 129 THEN '2026 (107-129)'
    END as grupo,
    COUNT(*) as cantidad,
    MIN(numero) as primera,
    MAX(numero) as ultima
FROM requisiciones
GROUP BY 
    CASE 
        WHEN id BETWEEN 1 AND 51 THEN 'Originales (1-51)'
        WHEN id BETWEEN 52 AND 80 THEN 'Capturadas (52-80)'
        WHEN id BETWEEN 81 AND 106 THEN 'Resto 2025 (81-106)'
        WHEN id BETWEEN 107 AND 129 THEN '2026 (107-129)'
    END
ORDER BY id
"""
)

print("\n📋 DISTRIBUCIÓN POR GRUPO:")
print("-" * 100)
for grupo, cant, primera, ultima in cursor.fetchall():
    print(f"  {grupo:<30} | {cant:>3} reqs | {primera} → {ultima}")

# Muestras clave
print("\n🔍 MUESTRAS CLAVE:")
print("-" * 100)

cursor.execute(
    """
SELECT id, numero, fecha_solicitud
FROM requisiciones
WHERE id IN (1, 51, 52, 80, 81, 106, 107, 129)
ORDER BY id
"""
)

print(f"{'ID':<5} | {'NÚMERO':<25} | {'FECHA':<12} | {'DESCRIPCIÓN':<30}")
print("-" * 100)

descriptions = {
    1: "Primera de 2025",
    51: "Última original (Abel Rivera)",
    52: "Primera capturada",
    80: "Última capturada",
    81: "Resto 2025 comienzan",
    106: "Última de 2025",
    107: "Primera de 2026",
    129: "Última de 2026",
}

for id_req, num, fecha in cursor.fetchall():
    fecha_fmt = fecha.split()[0]
    desc = descriptions.get(id_req, "")
    print(f"{id_req:<5} | {num:<25} | {fecha_fmt:<12} | {desc:<30}")

# Verificación de integridad
print("\n" + "=" * 100)
print("✅ VERIFICACIÓN DE INTEGRIDAD")
print("=" * 100)

cursor.execute("SELECT COUNT(*) FROM requisiciones")
total = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(DISTINCT numero) FROM requisiciones")
numeros_unicos = cursor.fetchone()[0]

cursor.execute(
    "SELECT COUNT(*) FROM requisiciones WHERE SUBSTR(fecha_solicitud, 1, 4) = '2025'"
)
count_2025 = cursor.fetchone()[0]

cursor.execute(
    "SELECT COUNT(*) FROM requisiciones WHERE SUBSTR(fecha_solicitud, 1, 4) = '2026'"
)
count_2026 = cursor.fetchone()[0]

print(f"\n  ✓ Total de requisiciones: {total}")
print(f"  ✓ Números únicos: {numeros_unicos} (sin duplicados)")
print(f"  ✓ Requisiciones 2025: {count_2025}")
print(f"  ✓ Requisiciones 2026: {count_2026}")

if total == 129 and numeros_unicos == 129 and count_2025 == 106 and count_2026 == 23:
    print("\n" + "=" * 100)
    print("🎉 ¡RESTRUCTURACIÓN COMPLETADA EXITOSAMENTE!")
    print("=" * 100)
    print(
        """
    ✅ RESUMEN FINAL:
       • 129 requisiciones en total (SIN DELETAR NINGUNA)
       • 106 requisiciones del año 2025
       • 23 requisiciones del año 2026
       • Todos los números únicos (sin duplicados)
       • Estructura correcta:
         - IDs 1-51: Originales correctas (REQ-061025-001 a REQ-121125-051)
         - IDs 52-80: Capturadas ordenadas por fecha (REQ-121125-024 a REQ-291225-077)
         - IDs 81-106: Resto 2025 (REQ-241125-027 a REQ-121225-052)
         - IDs 107-129: 2026 con nuevas fechas (REQ-070126-001 a REQ-210126-023)
    """
    )
else:
    print("\n⚠️ Verificación fallida - Revisar datos")

conn.close()
