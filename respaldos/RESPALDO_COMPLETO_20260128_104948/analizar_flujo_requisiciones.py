#!/usr/bin/env python3
"""
Análisis completo del flujo de requisiciones - Paco 28 enero 2026
"""
import sqlite3

conn = sqlite3.connect(r"instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("ANÁLISIS COMPLETO DEL FLUJO DE REQUISICIONES")
print("=" * 80)
print()

# 1. Campos vacíos en requisiciones
print("1. ANÁLISIS DE CAMPOS EN REQUISICIONES")
print("-" * 50)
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
print(f"Total requisiciones: {row[0]}")
print()
print(f"  solicitante_id:   {row[1]:>3} / {row[0]} ({100*row[1]//row[0]}%)")
print(f"  supervisor_id:    {row[2]:>3} / {row[0]} ({100*row[2]//row[0]}%)")
print(f"  coordinador_id:   {row[3]:>3} / {row[0]} ({100*row[3]//row[0]}%)")
print(f"  almacen_id:       {row[4]:>3} / {row[0]} ({100*row[4]//row[0]}%)")
print(f"  turno_id:         {row[5]:>3} / {row[0]} ({100*row[5]//row[0]}%)")
print(f"  area_id:          {row[6]:>3} / {row[0]} ({100*row[6]//row[0]}%)")
print(f"  fecha_aprobacion: {row[7]:>3} / {row[0]} ({100*row[7]//row[0]}%)")
print(f"  fecha_entrega:    {row[8]:>3} / {row[0]} ({100*row[8]//row[0]}%)")
print(f"  tipo_entrega:     {row[9]:>3} / {row[0]} ({100*row[9]//row[0]}%)")

# 2. Cantidad entregada por semana
print()
print("2. CANTIDAD_ENTREGADA EN REQUISICIONES_DETALLE POR SEMANA")
print("-" * 50)
cursor.execute(
    """
SELECT 
    r.semana,
    COUNT(*) as total_lineas,
    SUM(rd.cantidad_solicitada) as total_solicitado,
    SUM(rd.cantidad_entregada) as total_entregado,
    SUM(CASE WHEN rd.cantidad_entregada = 0 OR rd.cantidad_entregada IS NULL THEN 1 ELSE 0 END) as lineas_sin_entrega
FROM requisiciones_detalle rd
JOIN requisiciones r ON rd.requisicion_id = r.id
GROUP BY r.semana
ORDER BY CASE WHEN r.semana >= 41 THEN r.semana - 100 ELSE r.semana END
"""
)

print(
    f"{'Sem':<5} {'Líneas':<8} {'Solicitado':<12} {'Entregado':<12} {'Sin Entrega':<12} {'Status'}"
)
print("-" * 65)
for row in cursor.fetchall():
    sem, lineas, solic, entreg, sin_ent = row
    entreg = entreg or 0
    status = "✓ OK" if sin_ent == 0 else f"⚠ FALTA {sin_ent}"
    print(f"{sem:<5} {lineas:<8} {solic:<12.1f} {entreg:<12.1f} {sin_ent:<12} {status}")

# 3. Muestra de detalles sin cantidad_entregada
print()
print("3. MUESTRA DE LÍNEAS SIN CANTIDAD_ENTREGADA (Semana 47+)")
print("-" * 50)
cursor.execute(
    """
SELECT 
    rd.id as detalle_id,
    r.id as req_id,
    r.numero,
    r.semana,
    p.nombre as producto,
    rd.cantidad_solicitada,
    rd.cantidad_entregada
FROM requisiciones_detalle rd
JOIN requisiciones r ON rd.requisicion_id = r.id
JOIN productos p ON rd.producto_id = p.id
WHERE (r.semana >= 47 OR r.semana <= 1)
  AND (rd.cantidad_entregada = 0 OR rd.cantidad_entregada IS NULL)
ORDER BY r.semana, rd.id
LIMIT 15
"""
)

print(
    f"{'Det_ID':<8} {'Req_ID':<8} {'Numero':<15} {'Sem':<5} {'Producto':<25} {'Solic':<8} {'Entreg':<8}"
)
print("-" * 85)
for row in cursor.fetchall():
    prod = row[4][:24] if len(row[4]) > 24 else row[4]
    entreg = row[6] if row[6] else 0
    print(
        f"{row[0]:<8} {row[1]:<8} {row[2]:<15} {row[3]:<5} {prod:<25} {row[5]:<8.1f} {entreg:<8}"
    )

# 4. Resumen de lo que necesita corrección
print()
print("=" * 80)
print("4. RESUMEN DE CORRECCIONES NECESARIAS")
print("=" * 80)
print()

# Total de líneas sin cantidad_entregada
cursor.execute(
    """
SELECT COUNT(*) FROM requisiciones_detalle 
WHERE cantidad_entregada = 0 OR cantidad_entregada IS NULL
"""
)
sin_entrega = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total_lineas = cursor.fetchone()[0]

print(f"A) CANTIDAD_ENTREGADA:")
print(f"   - Total líneas de detalle: {total_lineas}")
print(f"   - Líneas sin cantidad_entregada: {sin_entrega}")
print(f"   - ACCIÓN: Copiar cantidad_solicitada a cantidad_entregada donde sea 0/NULL")
print()

# Entregas vacías
cursor.execute("SELECT COUNT(*) FROM entregas")
total_entregas = cursor.fetchone()[0]
print(f"B) TABLA ENTREGAS:")
print(f"   - Registros actuales: {total_entregas}")
print(f"   - ACCIÓN: Crear registros de entrega para las 106 requisiciones")
print()

# Usuarios para el flujo
cursor.execute("SELECT id, nombre, rol_id FROM usuarios ORDER BY id LIMIT 10")
print(f"C) USUARIOS DISPONIBLES PARA EL FLUJO:")
for u in cursor.fetchall():
    print(f"   - ID {u[0]}: {u[1]} (Rol: {u[2]})")

conn.close()
