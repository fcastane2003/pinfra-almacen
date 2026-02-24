#!/usr/bin/env python3
"""
Actualizar Destino y Observaciones desde Excel de Paco
28 enero 2026
"""
import pandas as pd
import sqlite3
from datetime import datetime

print("=== ACTUALIZANDO DESTINO Y OBSERVACIONES ===")
print()

# Leer Excel
excel_path = "REPORTE_REQUISICIONES_ENTREGADAS_20260128_084835.xlsx"
df = pd.read_excel(excel_path, sheet_name="Requisiciones_106")
print(f"Registros en Excel: {len(df)}")

# Conectar BD
conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Actualizar cada requisicion
actualizadas = 0
for _, row in df.iterrows():
    req_id = int(row["Requisicion_ID"])
    destino = row["Destino"] if pd.notna(row["Destino"]) else ""
    observaciones = row["Observaciones"] if pd.notna(row["Observaciones"]) else ""

    cursor.execute(
        """
        UPDATE requisiciones 
        SET destino = ?, observaciones = ?, actualizado_en = datetime('now')
        WHERE id = ?
    """,
        (destino, observaciones, req_id),
    )
    actualizadas += 1

conn.commit()
print(f"Requisiciones actualizadas: {actualizadas}")

# Verificar
print()
print("Verificacion:")
cursor.execute(
    "SELECT COUNT(*) FROM requisiciones WHERE destino IS NOT NULL AND destino != ''"
)
con_destino = cursor.fetchone()[0]
cursor.execute(
    "SELECT COUNT(*) FROM requisiciones WHERE observaciones IS NOT NULL AND observaciones != ''"
)
con_obs = cursor.fetchone()[0]

print(f"  Con destino: {con_destino}")
print(f"  Con observaciones: {con_obs}")

conn.close()
print()
print("*** ACTUALIZACION COMPLETADA ***")
