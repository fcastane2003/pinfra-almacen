# -*- coding: utf-8 -*-
"""
Generador de Reporte de Inventario
"""
import sqlite3
import pandas as pd
from datetime import datetime
import os

# Cambiar al directorio del proyecto
os.chdir(r"c:\Users\francisco.castaneda\almacen-pinfra")

# Conectar a la base de datos
conn = sqlite3.connect("instance/almacen_pinfra.db")

# Consulta principal
query = """
SELECT 
    p.sku AS SKU,
    p.nombre AS 'Nombre del Producto',
    COALESCE((
        SELECT SUM(mi.cantidad) 
        FROM movimientos_inventario mi 
        WHERE mi.producto_id = p.id AND mi.tipo = 'INVENTARIO_INICIAL'
    ), 0) AS 'Inventario Inicial',
    COALESCE((
        SELECT COUNT(DISTINCT oc.id)
        FROM ordenes_compra oc
        JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
        WHERE ocd.producto_id = p.id
    ), 0) AS 'Ordenes de Compra',
    COALESCE((
        SELECT COUNT(DISTINCT f.id)
        FROM facturas f
        JOIN facturas_detalle fd ON f.id = fd.factura_id
        WHERE fd.producto_id = p.id
    ), 0) AS 'Facturas',
    COALESCE((
        SELECT COUNT(DISTINCT r.id)
        FROM requisiciones r
        JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
        WHERE rd.producto_id = p.id
    ), 0) AS 'Num Requisiciones',
    COALESCE((
        SELECT SUM(rd.cantidad_entregada)
        FROM requisiciones r
        JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
        WHERE rd.producto_id = p.id AND r.estado IN ('Entregada', 'Recibida')
    ), 0) AS 'Unidades Entregadas',
    p.stock_actual AS 'Inventario Actual'
FROM productos p
ORDER BY p.sku
"""

# Ejecutar consulta
df = pd.read_sql_query(query, conn)
conn.close()

# Generar nombre de archivo con timestamp
filename = f'Reporte_Inventario_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'

# Guardar en Excel con formato
with pd.ExcelWriter(filename, engine="openpyxl") as writer:
    df.to_excel(writer, index=False, sheet_name="Inventario")

    # Ajustar anchos de columna
    worksheet = writer.sheets["Inventario"]
    for i, col in enumerate(df.columns):
        max_length = max(df[col].astype(str).apply(len).max(), len(col)) + 2
        worksheet.column_dimensions[chr(65 + i)].width = min(max_length, 50)

print(f"✅ Reporte generado exitosamente: {filename}")
print(f"📊 Total de productos: {len(df)}")
print()
print("Vista previa:")
print(df.to_string())
