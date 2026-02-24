#!/usr/bin/env python3
import sqlite3
import pandas as pd
from datetime import datetime

print("=== CORRECCIÓN TOTAL DE REQUISICIONES ===\n")

# Leer Excel correcto
excel_path = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\REPORTE_AUDITORIA_REQUISICIONES_COMPLETO_20260124_142143.xlsx"
df_excel = pd.read_excel(excel_path, sheet_name="Auditoria Requisiciones")

print("PASO 1: Limpiar BD")
conn = sqlite3.connect(
    r"c:\Users\francisco.castaneda\almacen-pinfra\instance\almacen_pinfra.db"
)
cursor = conn.cursor()

# Eliminar todas las requisiciones 107-129 completamente
print("  - Eliminando requisiciones 107-129...")
cursor.execute("DELETE FROM requisiciones WHERE id >= 107")
cursor.execute("DELETE FROM requisiciones_detalle WHERE requisicion_id >= 107")
conn.commit()

# Eliminar TODOS los detalles de las requisiciones 1-106
print("  - Limpiando detalles de requisiciones 1-106...")
cursor.execute("DELETE FROM requisiciones_detalle WHERE requisicion_id <= 106")
conn.commit()

print("\nPASO 2: Cargar detalles CORRECTOS desde Excel")

# Agrupar datos del Excel
excel_grouped = df_excel.groupby("ID").apply(lambda x: x.to_dict("records")).to_dict()

# Para cada requisición en Excel, obtener los productos correctos
for req_id in sorted(excel_grouped.keys()):
    items = excel_grouped[req_id]

    # Obtener productos únicos (ya que en Excel aparecen múltiples veces por detalles)
    productos_dict = {}
    for item in items:
        sku = item["Producto SKU"]
        nombre = item["Producto Nombre"]
        # Tomar la primera mención de cada producto
        if sku not in productos_dict:
            productos_dict[sku] = {
                "nombre": nombre,
                "cantidad": item["Cantidad Entregada"],
            }

    print(f"  REQ {req_id}: {len(productos_dict)} detalles únicos", end="")

    # Para cada producto único en la requisición, insertar detalle
    for sku, datos in productos_dict.items():
        # Buscar producto_id por SKU
        cursor.execute("SELECT id FROM productos WHERE sku = ?", (sku,))
        result = cursor.fetchone()
        if result:
            producto_id = result[0]
            cantidad = datos["cantidad"]

            # Insertar detalle
            cursor.execute(
                """
                INSERT INTO requisiciones_detalle 
                (requisicion_id, producto_id, cantidad_solicitada, cantidad_entregada, creado_en, actualizado_en)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (
                    req_id,
                    producto_id,
                    cantidad,
                    cantidad,
                    datetime.now(),
                    datetime.now(),
                ),
            )

    conn.commit()
    print(" ✓")

print("\nPASO 3: Verificar resultado")
cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE id <= 106")
total_reqs = cursor.fetchone()[0]

cursor.execute(
    """
    SELECT requisicion_id, COUNT(*) as count
    FROM requisiciones_detalle
    WHERE requisicion_id <= 106
    GROUP BY requisicion_id
    ORDER BY requisicion_id
"""
)

detalles_bd = {row[0]: row[1] for row in cursor.fetchall()}

print(f"Requisiciones 1-106: {total_reqs}")
print(f"Requisiciones con detalles: {len(detalles_bd)}")

# Comparar con Excel
detalles_excel = (
    df_excel.groupby("ID")
    .apply(lambda x: x[x["Producto SKU"].notna()]["Producto SKU"].nunique())
    .to_dict()
)

print(f"\nComparación (primeras 10):")
for req_id in range(1, 11):
    excel_count = len(df_excel[df_excel["ID"] == req_id]["Producto SKU"].unique())
    bd_count = detalles_bd.get(req_id, 0)
    estado = "✓" if excel_count == bd_count else "✗"
    print(f"  REQ {req_id:3d}: Excel={excel_count}, BD={bd_count} {estado}")

conn.close()
print("\n[✓] Corrección completada")
