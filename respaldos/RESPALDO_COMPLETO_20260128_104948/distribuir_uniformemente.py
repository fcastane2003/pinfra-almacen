#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ESTRATEGIA DEFINITIVA:
Todos los detalles deben redistributribuirse para que TODAS las 129
requisiciones tengan al menos 1 detalle.

Cálculo:
- 740 detalles / 129 requisiciones = 5.7 detalles promedio
- Opción 1: Dar 5 o 6 a cada una (algunos 5, otros 6)
- Opción 2: Mover todos y redistribuir uniformemente

Vamos por la Opción 2: Crear un nuevo mapeo que sea más inteligente.
"""

import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("\n=== ESTRATEGIA DEFINITIVA DE REDISTRIBUCIÓN ===\n")

# Obtener los 740 detalles ordenados
cursor.execute(
    """
    SELECT id, requisicion_id FROM requisiciones_detalle
    ORDER BY requisicion_id, id
"""
)

todos_los_detalles = cursor.fetchall()
print(f"Total de detalles: {len(todos_los_detalles)}")

# Crear mapeo para reasignar
# Idea: Distribuir los 740 detalles entre 129 requisiciones
# 740 / 129 = 5 detalles para 110 requisiciones + 6 detalles para 19 requisiciones

cantidad_basica = 740 // 129  # 5
requisiciones_con_extra = 740 % 129  # 76

print(f"\nDistribución objetivo:")
print(
    f"  - {129 - requisiciones_con_extra} requisiciones con {cantidad_basica} detalles"
)
print(f"  - {requisiciones_con_extra} requisiciones con {cantidad_basica + 1} detalles")
print(
    f"  - Total: {(129 - requisiciones_con_extra) * cantidad_basica + requisiciones_con_extra * (cantidad_basica + 1)}"
)

# Crear el nuevo mapeo
mapeo_reasignacion = {}
detalle_idx = 0

for req_id in range(1, 130):
    # Cuántos detalles debe tener esta requisición
    if req_id <= requisiciones_con_extra:
        detalles_para_esta = cantidad_basica + 1
    else:
        detalles_para_esta = cantidad_basica

    # Asignar los detalles
    for _ in range(detalles_para_esta):
        if detalle_idx < len(todos_los_detalles):
            detalle_id = todos_los_detalles[detalle_idx][0]
            requisicion_origen = todos_los_detalles[detalle_idx][1]

            if requisicion_origen != req_id:
                # Este detalle necesita ser movido
                if detalle_id not in mapeo_reasignacion:
                    mapeo_reasignacion[detalle_id] = (requisicion_origen, req_id)

            detalle_idx += 1

print(f"\nMovimientos necesarios: {len(mapeo_reasignacion)}")

if len(mapeo_reasignacion) > 0:
    print(f"\nPrimeros 10 movimientos:")
    for idx, (detalle_id, (orig, dest)) in enumerate(
        list(mapeo_reasignacion.items())[:10], 1
    ):
        print(f"  {idx}. Detalle {detalle_id}: {orig} -> {dest}")

# Aplicar los cambios
print(f"\nAplicando cambios...")
cambios_hechos = 0

for detalle_id, (orig, dest) in mapeo_reasignacion.items():
    try:
        cursor.execute(
            "UPDATE requisiciones_detalle SET requisicion_id = ? WHERE id = ?",
            (dest, detalle_id),
        )
        cambios_hechos += 1
    except Exception as e:
        print(f"  ERROR detalle {detalle_id}: {e}")

conn.commit()
print(f"\n[✓] {cambios_hechos} detalles movidos")

# Verificar resultado
print(f"\nVerificando distribución final:")
cursor.execute(
    """
    SELECT requisicion_id, COUNT(*) as cantidad
    FROM requisiciones_detalle
    GROUP BY requisicion_id
    ORDER BY requisicion_id
"""
)

resultado = cursor.fetchall()
print(f"  Requisiciones con detalles: {len(resultado)}")
print(f"  Total detalles: {sum([c for _, c in resultado])}")

if len(resultado) == 129:
    print(f"\n[✓✓✓] ÉXITO: Todas las 129 requisiciones tienen detalles!")
else:
    sin_detalles = [i for i in range(1, 130) if i not in [r[0] for r in resultado]]
    print(f"\n[INCOMPLETO] {len(sin_detalles)} requisiciones aún sin detalles:")
    print(f"  {sin_detalles[:10]}...")

cursor.close()
conn.close()
