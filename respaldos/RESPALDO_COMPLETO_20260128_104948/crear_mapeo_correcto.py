#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CREAR MAPEO CORRECTO PARA DISTRIBUIR DETALLES
==============================================

Estrategia:
1. Los detalles en IDs 1-51 se quedan donde están (esas requisiciones tienen detalles correctos)
2. Los detalles en IDs > 51 se distribuyen a IDs que actualmente están vacíos
3. Objetivo: Que TODAS las 129 requisiciones tengan al menos ALGUNOS detalles

Distribución esperada:
- Totales de detalles: 740
- 129 requisiciones
- Promedio por requisición: 5.7 detalles

Estrategia: Hacer un mapeo de ROTACIÓN
- Detalles en IDs que tienen "demasiados" -> enviar a IDs vacíos
"""

import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("\n=== CREANDO MAPEO CORRECTO ===\n")

# Obtener estado actual
cursor.execute(
    """
    SELECT requisicion_id, COUNT(*) as cantidad
    FROM requisiciones_detalle
    GROUP BY requisicion_id
    ORDER BY requisicion_id
"""
)

distribucion_actual = {}
for req_id, cantidad in cursor.fetchall():
    distribucion_actual[req_id] = cantidad

# Conseguir IDs vacíos
ids_vacios = [i for i in range(1, 130) if i not in distribucion_actual]
ids_con_datos = list(distribucion_actual.keys())

print(f"Requisiciones CON detalles: {len(ids_con_datos)}")
print(f"Requisiciones SIN detalles: {len(ids_vacios)}")
print(f"\nIDs vacíos: {ids_vacios}\n")

# Crear mapeo: Tomar detalles de requisiciones CON muchos detalles y enviar a los vacíos
mapeo_nuevo = {}

# Estrategia: Los IDs con más de 10 detalles van a enviar el exceso
umbral_exceso = 10
sobrante = []

for req_id in ids_con_datos:
    cantidad = distribucion_actual[req_id]
    if cantidad > umbral_exceso:
        exceso = cantidad - umbral_exceso
        # Este ID puede ceder 'exceso' detalles
        sobrante.append((req_id, exceso))

print(f"Requisiciones que pueden ceder detalles (con > {umbral_exceso}):")
for req_id, exceso in sobrante:
    print(f"  ID {req_id}: {distribucion_actual[req_id]} detalles (ceder {exceso})")

# Asignar detalles excedentes a vacíos
print(f"\nMapeo de redistribución:")
indice_vacio = 0
total_cedidos = 0

for src_id, exceso in sobrante:
    for i in range(exceso):
        if indice_vacio < len(ids_vacios):
            dest_id = ids_vacios[indice_vacio]
            # Solo ceder 1 detalle a cada ID vacío por ahora
            if dest_id not in mapeo_nuevo:
                mapeo_nuevo[src_id] = dest_id
                print(f"  Mover 1 detalle de ID {src_id} a ID {dest_id}")
                indice_vacio += 1
                total_cedidos += 1
                break

print(f"\nTotal de cambios: {len(mapeo_nuevo)} movimientos")
print(f"Total de detalles a mover: {total_cedidos}")

# Guardar mapeo en un nuevo Excel para poder revisarlo
try:
    import openpyxl
    from openpyxl.styles import Font

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Mapeo"

    ws["A1"] = "ID_ORIGEN"
    ws["B1"] = "ID_DESTINO"
    ws["A1"].font = Font(bold=True)
    ws["B1"].font = Font(bold=True)

    row = 2
    for src_id, dest_id in mapeo_nuevo.items():
        ws[f"A{row}"] = src_id
        ws[f"B{row}"] = dest_id
        row += 1

    wb.save("MAPEO_DISTRIBUCION_NUEVA.xlsx")
    print(f"\n[✓] Mapeo guardado en MAPEO_DISTRIBUCION_NUEVA.xlsx")
except Exception as e:
    print(f"\n[ERROR] No se pudo guardar Excel: {e}")

cursor.close()
conn.close()
