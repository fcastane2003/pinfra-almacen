#!/usr/bin/env python3
"""
COMPLETAR FLUJO DE REQUISICIONES - Paco 28 enero 2026

Este script completa todos los campos faltantes en las requisiciones:
1. cantidad_entregada = cantidad_solicitada (para líneas con 0/NULL)
2. supervisor_id = Belem Garibay (ID 4) - Supervisora de Intendencia
3. coordinador_id = Cesar Daniel Carpio (ID 2) - Coordinador
4. almacen_id = Francisco Castañeda (ID 3) - Almacén
5. area_id = 2 (Intendencia)
6. turno_id donde esté vacío
7. fecha_aprobacion = fecha_solicitud + 1 día (o mismo día)
8. tipo_entrega = 'COMPLETA'
9. Crear registros en tabla ENTREGAS
"""
import sqlite3
from datetime import datetime, timedelta

conn = sqlite3.connect(r"instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 70)
print("COMPLETANDO FLUJO DE REQUISICIONES")
print("=" * 70)
print()

# ============================================================================
# BACKUP PRIMERO
# ============================================================================
print("0. Creando respaldo de seguridad...")
import shutil

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_file = f"instance/almacen_pinfra_BACKUP_FLUJO_{timestamp}.db"
shutil.copy("instance/almacen_pinfra.db", backup_file)
print(f"   Respaldo: {backup_file}")
print()

# ============================================================================
# 1. ACTUALIZAR CANTIDAD_ENTREGADA EN REQUISICIONES_DETALLE
# ============================================================================
print("1. Actualizando cantidad_entregada en requisiciones_detalle...")

# Ver cuántos necesitan actualización
cursor.execute(
    """
SELECT COUNT(*) FROM requisiciones_detalle 
WHERE cantidad_entregada IS NULL OR cantidad_entregada = 0
"""
)
sin_entrega = cursor.fetchone()[0]
print(f"   Líneas sin cantidad_entregada: {sin_entrega}")

# Actualizar: cantidad_entregada = cantidad_solicitada donde sea 0 o NULL
cursor.execute(
    """
UPDATE requisiciones_detalle 
SET cantidad_entregada = cantidad_solicitada,
    actualizado_en = datetime('now')
WHERE cantidad_entregada IS NULL OR cantidad_entregada = 0
"""
)
actualizados_detalle = cursor.rowcount
print(f"   Líneas actualizadas: {actualizados_detalle}")

# ============================================================================
# 2. COMPLETAR CAMPOS EN REQUISICIONES
# ============================================================================
print()
print("2. Completando campos en requisiciones...")

# IDs de usuarios para el flujo
SUPERVISOR_ID = 4  # Belem Garibay Salas - Supervisor de Intendencia
COORDINADOR_ID = 2  # Cesar Daniel Carpio Jurado - Coordinador
ALMACEN_ID = 3  # Francisco Castañeda Monroy - Almacén
AREA_ID = 2  # Intendencia
TURNO_DEFAULT = 1  # Matutino (por defecto)

# Actualizar supervisor_id donde esté vacío
cursor.execute(
    """
UPDATE requisiciones 
SET supervisor_id = ?
WHERE supervisor_id IS NULL
""",
    (SUPERVISOR_ID,),
)
print(f"   supervisor_id actualizado: {cursor.rowcount} registros")

# Actualizar coordinador_id donde esté vacío
cursor.execute(
    """
UPDATE requisiciones 
SET coordinador_id = ?
WHERE coordinador_id IS NULL
""",
    (COORDINADOR_ID,),
)
print(f"   coordinador_id actualizado: {cursor.rowcount} registros")

# Actualizar almacen_id donde esté vacío
cursor.execute(
    """
UPDATE requisiciones 
SET almacen_id = ?
WHERE almacen_id IS NULL
""",
    (ALMACEN_ID,),
)
print(f"   almacen_id actualizado: {cursor.rowcount} registros")

# Actualizar area_id donde esté vacío
cursor.execute(
    """
UPDATE requisiciones 
SET area_id = ?
WHERE area_id IS NULL
""",
    (AREA_ID,),
)
print(f"   area_id actualizado: {cursor.rowcount} registros")

# Actualizar turno_id donde esté vacío (usar matutino por defecto)
cursor.execute(
    """
UPDATE requisiciones 
SET turno_id = ?
WHERE turno_id IS NULL
""",
    (TURNO_DEFAULT,),
)
print(f"   turno_id actualizado: {cursor.rowcount} registros")

# Actualizar fecha_aprobacion = fecha_solicitud (mismo día, aprobación inmediata)
cursor.execute(
    """
UPDATE requisiciones 
SET fecha_aprobacion = fecha_solicitud
WHERE fecha_aprobacion IS NULL
"""
)
print(f"   fecha_aprobacion actualizado: {cursor.rowcount} registros")

# Actualizar tipo_entrega = 'COMPLETA'
cursor.execute(
    """
UPDATE requisiciones 
SET tipo_entrega = 'COMPLETA'
WHERE tipo_entrega IS NULL OR tipo_entrega = ''
"""
)
print(f"   tipo_entrega actualizado: {cursor.rowcount} registros")

# Actualizar actualizado_en
cursor.execute(
    """
UPDATE requisiciones 
SET actualizado_en = datetime('now')
"""
)

# ============================================================================
# 3. CREAR REGISTROS EN TABLA ENTREGAS
# ============================================================================
print()
print("3. Creando registros en tabla entregas...")

# Primero verificar si ya hay entregas
cursor.execute("SELECT COUNT(*) FROM entregas")
entregas_existentes = cursor.fetchone()[0]
print(f"   Entregas existentes: {entregas_existentes}")

if entregas_existentes == 0:
    # Obtener todas las requisiciones para crear entregas
    cursor.execute(
        """
    SELECT id, fecha_entrega, solicitante_id, observaciones
    FROM requisiciones
    ORDER BY id
    """
    )
    requisiciones = cursor.fetchall()

    entregas_creadas = 0
    for req in requisiciones:
        req_id = req[0]
        fecha_entrega = req[1]
        recibido_por = req[2]  # El solicitante recibe
        observaciones = req[3] if req[3] else ""

        cursor.execute(
            """
        INSERT INTO entregas (
            requisicion_id, fecha_entrega, entregado_por_id, recibido_por_id,
            tipo_entrega, observaciones, creado_en, actualizado_en
        ) VALUES (?, ?, ?, ?, 'COMPLETA', ?, datetime('now'), datetime('now'))
        """,
            (req_id, fecha_entrega, ALMACEN_ID, recibido_por, observaciones),
        )
        entregas_creadas += 1

    print(f"   Entregas creadas: {entregas_creadas}")
else:
    print("   Ya existen entregas, no se crean nuevas")

# ============================================================================
# COMMIT
# ============================================================================
conn.commit()

# ============================================================================
# VERIFICACIÓN FINAL
# ============================================================================
print()
print("=" * 70)
print("VERIFICACIÓN FINAL")
print("=" * 70)
print()

# Verificar requisiciones
cursor.execute(
    """
SELECT 
    COUNT(*) as total,
    SUM(CASE WHEN solicitante_id IS NOT NULL THEN 1 ELSE 0 END) as con_solicitante,
    SUM(CASE WHEN supervisor_id IS NOT NULL THEN 1 ELSE 0 END) as con_supervisor,
    SUM(CASE WHEN coordinador_id IS NOT NULL THEN 1 ELSE 0 END) as con_coordinador,
    SUM(CASE WHEN almacen_id IS NOT NULL THEN 1 ELSE 0 END) as con_almacen,
    SUM(CASE WHEN turno_id IS NOT NULL THEN 1 ELSE 0 END) as con_turno,
    SUM(CASE WHEN area_id IS NOT NULL THEN 1 ELSE 0 END) as con_area,
    SUM(CASE WHEN fecha_aprobacion IS NOT NULL THEN 1 ELSE 0 END) as con_fecha_aprobacion,
    SUM(CASE WHEN fecha_entrega IS NOT NULL THEN 1 ELSE 0 END) as con_fecha_entrega,
    SUM(CASE WHEN tipo_entrega IS NOT NULL AND tipo_entrega != '' THEN 1 ELSE 0 END) as con_tipo_entrega
FROM requisiciones
"""
)
row = cursor.fetchone()

print("REQUISICIONES:")
print(f"  Total: {row[0]}")
print(
    f"  solicitante_id:   {row[1]:>3} / {row[0]} ({'✓ 100%' if row[1] == row[0] else '⚠ INCOMPLETO'})"
)
print(
    f"  supervisor_id:    {row[2]:>3} / {row[0]} ({'✓ 100%' if row[2] == row[0] else '⚠ INCOMPLETO'})"
)
print(
    f"  coordinador_id:   {row[3]:>3} / {row[0]} ({'✓ 100%' if row[3] == row[0] else '⚠ INCOMPLETO'})"
)
print(
    f"  almacen_id:       {row[4]:>3} / {row[0]} ({'✓ 100%' if row[4] == row[0] else '⚠ INCOMPLETO'})"
)
print(
    f"  turno_id:         {row[5]:>3} / {row[0]} ({'✓ 100%' if row[5] == row[0] else '⚠ INCOMPLETO'})"
)
print(
    f"  area_id:          {row[6]:>3} / {row[0]} ({'✓ 100%' if row[6] == row[0] else '⚠ INCOMPLETO'})"
)
print(
    f"  fecha_aprobacion: {row[7]:>3} / {row[0]} ({'✓ 100%' if row[7] == row[0] else '⚠ INCOMPLETO'})"
)
print(
    f"  fecha_entrega:    {row[8]:>3} / {row[0]} ({'✓ 100%' if row[8] == row[0] else '⚠ INCOMPLETO'})"
)
print(
    f"  tipo_entrega:     {row[9]:>3} / {row[0]} ({'✓ 100%' if row[9] == row[0] else '⚠ INCOMPLETO'})"
)

# Verificar detalles
print()
cursor.execute(
    """
SELECT 
    COUNT(*) as total,
    SUM(CASE WHEN cantidad_entregada > 0 THEN 1 ELSE 0 END) as con_entrega
FROM requisiciones_detalle
"""
)
row = cursor.fetchone()
print("REQUISICIONES_DETALLE:")
print(f"  Total: {row[0]}")
print(
    f"  con cantidad_entregada: {row[1]:>3} / {row[0]} ({'✓ 100%' if row[1] == row[0] else '⚠ INCOMPLETO'})"
)

# Verificar entregas
print()
cursor.execute("SELECT COUNT(*) FROM entregas")
total_entregas = cursor.fetchone()[0]
print("ENTREGAS:")
print(
    f"  Total: {total_entregas} ({'✓ 106 entregas' if total_entregas == 106 else '⚠ REVISAR'})"
)

# Verificar cantidad_entregada por semana (tabla resumen)
print()
print("RESUMEN POR SEMANA (cantidad_entregada):")
print("-" * 60)
cursor.execute(
    """
SELECT 
    r.semana,
    SUM(rd.cantidad_solicitada) as total_solicitado,
    SUM(rd.cantidad_entregada) as total_entregado
FROM requisiciones_detalle rd
JOIN requisiciones r ON rd.requisicion_id = r.id
GROUP BY r.semana
ORDER BY CASE WHEN r.semana >= 41 THEN r.semana - 100 ELSE r.semana END
"""
)

print(f"{'Sem':<6} {'Solicitado':<15} {'Entregado':<15} {'Status'}")
print("-" * 50)
for row in cursor.fetchall():
    status = "✓ OK" if row[1] == row[2] else f"⚠ Dif: {row[1] - row[2]:.1f}"
    print(f"{row[0]:<6} {row[1]:<15.1f} {row[2]:<15.1f} {status}")

conn.close()

print()
print("=" * 70)
print("*** FLUJO DE REQUISICIONES COMPLETADO EXITOSAMENTE ***")
print("=" * 70)
