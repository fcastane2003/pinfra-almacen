#!/usr/bin/env python3
"""
Auditoría de columnas: Semana, Destino, Observaciones
Paco - 27 enero 2026
"""
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 60)
print("AUDITORÍA DE COLUMNAS: SEMANA, DESTINO, OBSERVACIONES")
print("=" * 60)

# 1. SEMANA
print()
print("=== 1. COLUMNA SEMANA ===")
cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE semana IS NULL")
sin_semana = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE semana IS NOT NULL")
con_semana = cursor.fetchone()[0]
print(f"Con semana: {con_semana}")
print(f"Sin semana (NULL): {sin_semana}")

if sin_semana > 0:
    print()
    print("Requisiciones SIN semana (primeras 20):")
    cursor.execute(
        """
        SELECT id, numero, fecha_solicitud, semana 
        FROM requisiciones 
        WHERE semana IS NULL 
        ORDER BY id 
        LIMIT 20
    """
    )
    for row in cursor.fetchall():
        print(f"  ID {row[0]:3d}: {row[1]} | Fecha: {row[2]} | Semana: {row[3]}")

# 2. DESTINO
print()
print("=== 2. COLUMNA DESTINO ===")
cursor.execute(
    "SELECT COUNT(*) FROM requisiciones WHERE destino IS NULL OR destino = ''"
)
sin_destino = cursor.fetchone()[0]
cursor.execute(
    "SELECT COUNT(*) FROM requisiciones WHERE destino IS NOT NULL AND destino != ''"
)
con_destino = cursor.fetchone()[0]
print(f"Con destino: {con_destino}")
print(f"Sin destino (NULL o vacio): {sin_destino}")

print()
print("Valores de destino encontrados:")
cursor.execute(
    "SELECT destino, COUNT(*) as cnt FROM requisiciones GROUP BY destino ORDER BY cnt DESC"
)
for row in cursor.fetchall():
    destino_val = row[0] if row[0] else "(VACIO/NULL)"
    print(f'  "{destino_val}": {row[1]} requisiciones')

if sin_destino > 0:
    print()
    print("Requisiciones SIN destino:")
    cursor.execute(
        """
        SELECT id, numero, destino 
        FROM requisiciones 
        WHERE destino IS NULL OR destino = ''
        ORDER BY id
    """
    )
    for row in cursor.fetchall():
        print(f"  ID {row[0]:3d}: {row[1]}")

# 3. OBSERVACIONES
print()
print("=== 3. COLUMNA OBSERVACIONES ===")
cursor.execute(
    "SELECT COUNT(*) FROM requisiciones WHERE observaciones IS NULL OR observaciones = ''"
)
sin_obs = cursor.fetchone()[0]
cursor.execute(
    "SELECT COUNT(*) FROM requisiciones WHERE observaciones IS NOT NULL AND observaciones != ''"
)
con_obs = cursor.fetchone()[0]
print(f"Con observaciones: {con_obs}")
print(f"Sin observaciones: {sin_obs}")

# Buscar observaciones duplicadas (el problema que menciona Paco)
print()
print("Buscando OBSERVACIONES DUPLICADAS (posible bug):")
cursor.execute(
    """
    SELECT observaciones, COUNT(*) as cnt, GROUP_CONCAT(id) as ids
    FROM requisiciones 
    WHERE observaciones IS NOT NULL AND observaciones != ''
    GROUP BY observaciones 
    HAVING COUNT(*) > 1
    ORDER BY cnt DESC
"""
)
duplicadas = cursor.fetchall()
if duplicadas:
    print(f"*** ALERTA: Se encontraron {len(duplicadas)} observaciones duplicadas ***")
    for row in duplicadas:
        obs_preview = row[0][:60] + "..." if len(row[0]) > 60 else row[0]
        print(f'  "{obs_preview}"')
        print(f"    Aparece en {row[1]} requisiciones: IDs {row[2]}")
else:
    print("  No se encontraron observaciones duplicadas")

# Mostrar todas las observaciones para revisión
print()
print("Todas las observaciones capturadas:")
cursor.execute(
    """
    SELECT id, numero, observaciones 
    FROM requisiciones 
    WHERE observaciones IS NOT NULL AND observaciones != ''
    ORDER BY id
"""
)
for row in cursor.fetchall():
    obs_preview = row[2][:50] + "..." if len(row[2]) > 50 else row[2]
    print(f'  ID {row[0]:3d}: {row[1]} -> "{obs_preview}"')

conn.close()

print()
print("=" * 60)
print("FIN DE AUDITORÍA")
print("=" * 60)
