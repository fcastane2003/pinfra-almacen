#!/usr/bin/env python3
import sqlite3
import pandas as pd

# Leer datos correctos del Excel
excel_path = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\REPORTE_AUDITORIA_REQUISICIONES_COMPLETO_20260124_142143.xlsx"
df_excel = pd.read_excel(excel_path, sheet_name="Auditoria Requisiciones")

# Contar detalles por requisición en Excel
detalles_excel = df_excel.groupby("ID").size().to_dict()

print("=== ANÁLISIS DE REQUISICIONES ===\n")
print(f"Requisiciones en Excel: {len(detalles_excel)}")
print(f"Detalles totales en Excel: {sum(detalles_excel.values())}")

# Conectar a BD
conn = sqlite3.connect(
    r"c:\Users\francisco.castaneda\almacen-pinfra\instance\almacen_pinfra.db"
)
cursor = conn.cursor()

# Contar detalles por requisición en BD
cursor.execute(
    """
    SELECT requisicion_id, COUNT(*) as count
    FROM requisiciones_detalle
    GROUP BY requisicion_id
    ORDER BY requisicion_id
"""
)

detalles_bd = {row[0]: row[1] for row in cursor.fetchall()}

print(f"Requisiciones en BD: {len(detalles_bd)}")
print(f"Detalles totales en BD: {sum(detalles_bd.values())}\n")

# Comparar y encontrar discrepancias
print("=== REQUISICIONES CON DISCREPANCIAS ===\n")

discrepancias = []
for req_id in sorted(detalles_excel.keys()):
    excel_count = detalles_excel[req_id]
    bd_count = detalles_bd.get(req_id, 0)

    if excel_count != bd_count:
        discrepancias.append(
            {
                "req_id": req_id,
                "excel": excel_count,
                "bd": bd_count,
                "diferencia": bd_count - excel_count,
            }
        )
        print(
            f"REQ {req_id:3d}: Excel={excel_count:2d}, BD={bd_count:2d}, Diferencia={bd_count-excel_count:+d}"
        )

if not discrepancias:
    print("✓ Todas las requisiciones tienen el conteo correcto")
else:
    print(f"\n=== RESUMEN ===")
    print(f"Requisiciones con discrepancias: {len(discrepancias)}")
    print(
        f"Total detalles extra en BD: {sum([d['diferencia'] for d in discrepancias if d['diferencia'] > 0])}"
    )
    print(
        f"Total detalles faltantes: {sum([d['diferencia'] for d in discrepancias if d['diferencia'] < 0])}"
    )

# Requisiciones en BD que NO están en Excel (107-129)
print(f"\n=== REQUISICIONES SIN DATOS EN EXCEL ===")
reqs_extra = [req_id for req_id in detalles_bd.keys() if req_id > 106]
if reqs_extra:
    for req_id in reqs_extra:
        print(f"REQ {req_id}: {detalles_bd[req_id]} detalles (NO existe en Excel)")
else:
    print("Ninguna")

conn.close()
