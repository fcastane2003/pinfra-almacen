#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CORRECCIÓN DEFINITIVA DE DETALLES
---------------------------------
El mapeo correcto es:
- ID_ACTUAL (donde están ahora) -> ID_CORRECTO (dónde deberían estar)

Problema actual:
- Detalles en IDs 1-51, 72-100, 109-129
- Detalles faltando en IDs 52-71 y otros

Estrategia:
1. Lee el mapeo del Excel
2. Para CADA mapeo, mueve detalles de ID_ACTUAL a ID_CORRECTO
3. Usa orden INVERSO para evitar conflictos
"""

import sqlite3
import openpyxl
from collections import defaultdict

# PASO 1: Cargar mapeo
print("\n[PASO 1] Cargando mapeo de correcciones...")
wb = openpyxl.load_workbook("Archivos Compartidos/CORRECCIONES_IDS.xlsx")
ws = wb.active

mapeo = {}  # id_actual -> id_correcto
for row in range(2, ws.max_row + 1):
    id_actual = ws[f"A{row}"].value
    id_correcto = ws[f"B{row}"].value
    if id_actual and id_correcto:
        mapeo[id_actual] = id_correcto

print(f"[OK] {len(mapeo)} correcciones cargadas")

# PASO 2: Conectar a BD
print("\n[PASO 2] Conectando a base de datos...")
conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# PASO 3: Mostrar estado actual
print("\n[PASO 3] Estado ANTES de correcciones:")
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
detalles_antes = cursor.fetchone()[0]
print(f"  Total detalles: {detalles_antes}")

# Contar detalles por destino esperado
cursor.execute(
    """
    SELECT requisicion_id, COUNT(*) as cantidad
    FROM requisiciones_detalle
    GROUP BY requisicion_id
    ORDER BY requisicion_id
"""
)
estado_actual = {row[0]: row[1] for row in cursor.fetchall()}
print(f"\n  Detalles en IDs destino esperados:")
for dest_id, cantidad in sorted(estado_actual.items()):
    if dest_id in mapeo.values():
        print(f"    ID {dest_id}: {cantidad} detalles (CORRECTO)")

print(f"\n  Detalles en IDs origen (que deberían estar vacíos):")
for src_id, dest_id in sorted(mapeo.items()):
    if src_id in estado_actual:
        print(
            f"    ID {src_id}: {estado_actual[src_id]} detalles -> deberían ir a ID {dest_id}"
        )

# PASO 4: Aplicar correcciones en orden INVERSO
print("\n[PASO 4] Aplicando correcciones en orden INVERSO...")
orden_inverso = list(reversed(sorted(mapeo.items())))
errores = []
movidos = 0

for idx, (id_actual, id_correcto) in enumerate(orden_inverso, 1):
    try:
        # Verificar que existan
        cursor.execute("SELECT id FROM requisiciones WHERE id = ?", (id_actual,))
        if not cursor.fetchone():
            errores.append(f"  [WARN] ID {id_actual} no existe en requisiciones")
            continue

        cursor.execute("SELECT id FROM requisiciones WHERE id = ?", (id_correcto,))
        if not cursor.fetchone():
            errores.append(f"  [WARN] ID {id_correcto} no existe en requisiciones")
            continue

        # Mover detalles
        cursor.execute(
            "UPDATE requisiciones_detalle SET requisicion_id = ? WHERE requisicion_id = ?",
            (id_correcto, id_actual),
        )

        affected = cursor.rowcount
        if affected > 0:
            movidos += affected
            if idx % 10 == 0 or idx <= 3 or idx >= len(orden_inverso) - 2:
                print(
                    f"  [{idx}/{len(orden_inverso)}] ID {id_actual} -> {id_correcto} ({affected} detalles)"
                )

    except Exception as e:
        errores.append(f"  [ERROR] {id_actual} -> {id_correcto}: {e}")

conn.commit()

# PASO 5: Verificar resultados
print("\n[PASO 5] Estado DESPUÉS de correcciones:")
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
detalles_despues = cursor.fetchone()[0]
print(f"  Total detalles: {detalles_despues}")
print(f"  Detalles movidos: {movidos}")
print(f"  Diferencia: {detalles_antes - detalles_despues} (debe ser 0)")

# Verificar distribución final
print(f"\n  Detalles por requisicion (muestra primeros 60 y últimos):")
cursor.execute(
    """
    SELECT requisicion_id, COUNT(*) as cantidad
    FROM requisiciones_detalle
    GROUP BY requisicion_id
    ORDER BY requisicion_id
"""
)
distribucion_final = [(row[0], row[1]) for row in cursor.fetchall()]

# Mostrar primeros
for req_id, cantidad in distribucion_final[:12]:
    print(f"    ID {req_id}: {cantidad} detalles")
print("    ...")

# Mostrar últimos
for req_id, cantidad in distribucion_final[-12:]:
    print(f"    ID {req_id}: {cantidad} detalles")

# Mostrar vacíos
vacio_count = 129 - len(distribucion_final)
if vacio_count > 0:
    sin_detalles = [i for i in range(1, 130) if i not in estado_actual]
    print(f"\n  IDs SIN detalles: {len(sin_detalles)}")
    print(f"    {sin_detalles}")

# PASO 6: Errores
if errores:
    print(f"\n[ADVERTENCIAS] {len(errores)} problemas encontrados:")
    for error in errores[:10]:
        print(error)
    if len(errores) > 10:
        print(f"  ... y {len(errores) - 10} más")

print("\n[✓] CORRECCIÓN COMPLETADA")

cursor.close()
conn.close()
