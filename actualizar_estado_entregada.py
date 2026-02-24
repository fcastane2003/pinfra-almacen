#!/usr/bin/env python3
"""
Actualizar estado a ENTREGADA y fecha_entrega - Paco 27 enero 2026
"""
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=== ACTUALIZANDO REQUISICIONES ===")
print()

# Ver estado actual antes del cambio
cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE estado IS NULL OR estado = ''")
sin_estado = cursor.fetchone()[0]
print(f"Requisiciones sin estado (a actualizar): {sin_estado}")

cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE estado = 'ENTREGADA'")
entregadas_antes = cursor.fetchone()[0]
print(f"Requisiciones ENTREGADA (antes): {entregadas_antes}")

# Actualizar estado y fecha_entrega
cursor.execute(
    """
    UPDATE requisiciones 
    SET estado = 'ENTREGADA',
        fecha_entrega = fecha_solicitud,
        actualizado_en = datetime('now')
    WHERE estado IS NULL OR estado = ''
"""
)
actualizadas = cursor.rowcount
conn.commit()

print()
print(f"Requisiciones actualizadas: {actualizadas}")

# Verificar después
cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE estado = 'ENTREGADA'")
entregadas_despues = cursor.fetchone()[0]
print(f"Requisiciones ENTREGADA (despues): {entregadas_despues}")

cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE estado IS NULL OR estado = ''")
sin_estado_despues = cursor.fetchone()[0]
print(f"Requisiciones sin estado (despues): {sin_estado_despues}")

# Verificar fechas
cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE fecha_entrega IS NOT NULL")
con_fecha = cursor.fetchone()[0]
print(f"Requisiciones con fecha_entrega: {con_fecha}")

conn.close()
print()
print("*** ACTUALIZACION COMPLETADA ***")
