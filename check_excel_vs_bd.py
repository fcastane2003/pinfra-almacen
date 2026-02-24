#!/usr/bin/env python3
import pandas as pd
import sqlite3

conn = sqlite3.connect(
    r"c:\Users\francisco.castaneda\almacen-pinfra\instance\almacen_pinfra.db"
)
cursor = conn.cursor()

# Obtener estructura de requisiciones
cursor.execute("PRAGMA table_info(requisiciones)")
cols = cursor.fetchall()
print("Columnas en tabla requisiciones:")
for col in cols:
    print(f"  {col[1]}")

print("\n=== ESTADO ACTUAL DE LA BD ===")
# Contar requisiciones
cursor.execute("SELECT COUNT(*) FROM requisiciones")
total_reqs = cursor.fetchone()[0]
print(f"Total requisiciones: {total_reqs}")

# Contar detalles
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total_detalles = cursor.fetchone()[0]
print(f"Total detalles: {total_detalles}")

# Muestra de requisiciones
cursor.execute("SELECT id FROM requisiciones ORDER BY id DESC LIMIT 10")
print("Ultimas 10 IDs en BD:")
for row in cursor.fetchall():
    print(f"  {row[0]}")

# Verificar datos en Excel
print("\n=== VERIFICACIÓN DE DATOS EN EXCEL ===")
ruta_excel = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\REPORTE_AUDITORIA_REQUISICIONES_COMPLETO_20260124_142143.xlsx"
df_excel = pd.read_excel(ruta_excel, sheet_name="Auditoria Requisiciones")

print(f"Total filas en Excel: {len(df_excel)}")
print(f"Total IDs unicos en Excel: {df_excel.iloc[:, 0].nunique()}")

# Mostrar rango de IDs
id_col = df_excel.iloc[:, 0]
print(f"Rango de IDs en Excel: {int(id_col.min())} - {int(id_col.max())}")

# Comparar
print("\n=== COMPARACION ===")
ids_en_bd = set()
cursor.execute("SELECT id FROM requisiciones")
for row in cursor.fetchall():
    ids_en_bd.add(row[0])

ids_en_excel = set(df_excel.iloc[:, 0].unique())

print(f"IDs en BD: {sorted(ids_en_bd)}")
print(f"\nIDs en Excel: {sorted(ids_en_excel)}")

ids_solo_excel = ids_en_excel - ids_en_bd
ids_solo_bd = ids_en_bd - ids_en_excel

print(f"\nIDs solo en Excel (no en BD): {sorted(ids_solo_excel)}")
print(f"IDs solo en BD (no en Excel): {sorted(ids_solo_bd)}")

conn.close()
