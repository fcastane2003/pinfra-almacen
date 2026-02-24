#!/usr/bin/env python3
"""
Generar Excel con requisiciones actualizadas - Paco 27 enero 2026
"""
import sqlite3
import pandas as pd
from datetime import datetime

conn = sqlite3.connect(r"instance/almacen_pinfra.db")

print("Generando reporte Excel con requisiciones actualizadas...")

# 1. REQUISICIONES (106 registros)
query_requisiciones = """
SELECT 
    r.id as Requisicion_ID,
    r.numero as Numero_Requisicion,
    r.estado as Estado,
    r.fecha_solicitud as Fecha_Solicitud,
    r.fecha_entrega as Fecha_Entrega,
    r.semana as Semana,
    r.destino as Destino,
    r.observaciones as Observaciones
FROM requisiciones r
ORDER BY r.id
"""
df_requisiciones = pd.read_sql_query(query_requisiciones, conn)
print(f"  - Requisiciones: {len(df_requisiciones)} registros")

# Contar estados
estados = df_requisiciones["Estado"].value_counts()
for estado, count in estados.items():
    print(f"    - {estado}: {count}")

# 2. REQUISICIONES DETALLE (591 registros)
query_detalles = """
SELECT 
    rd.id as Detalle_ID,
    rd.requisicion_id as Requisicion_ID,
    r.numero as Numero_Requisicion,
    r.estado as Estado_Requisicion,
    r.fecha_solicitud as Fecha_Solicitud,
    r.fecha_entrega as Fecha_Entrega,
    r.semana as Semana,
    r.destino as Destino,
    rd.producto_id as Producto_ID,
    p.sku as Producto_SKU,
    p.nombre as Producto_Nombre,
    rd.cantidad_solicitada as Cantidad_Solicitada,
    rd.cantidad_entregada as Cantidad_Entregada,
    p.stock_actual as Stock_Actual_Producto
FROM requisiciones_detalle rd
JOIN requisiciones r ON rd.requisicion_id = r.id
JOIN productos p ON rd.producto_id = p.id
ORDER BY rd.id
"""
df_detalles = pd.read_sql_query(query_detalles, conn)
print(f"  - Requisiciones detalle: {len(df_detalles)} registros")

# 3. PRODUCTOS SIN STOCK
query_sin_stock = """
SELECT 
    p.id as Producto_ID,
    p.sku as SKU,
    p.nombre as Nombre,
    p.descripcion as Descripcion,
    p.stock_actual as Stock_Actual,
    p.stock_minimo as Stock_Minimo,
    p.stock_maximo as Stock_Maximo,
    p.costo_promedio as Costo_Promedio,
    p.costo_unitario as Costo_Unitario
FROM productos p
WHERE p.stock_actual = 0
ORDER BY p.id
"""
df_sin_stock = pd.read_sql_query(query_sin_stock, conn)
print(f"  - Productos sin stock: {len(df_sin_stock)} registros")

conn.close()

# Crear archivo Excel
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"REPORTE_REQUISICIONES_ENTREGADAS_{timestamp}.xlsx"

with pd.ExcelWriter(filename, engine="openpyxl") as writer:
    df_requisiciones.to_excel(writer, sheet_name="Requisiciones_106", index=False)
    df_detalles.to_excel(writer, sheet_name="Requisiciones_Detalle_591", index=False)
    df_sin_stock.to_excel(writer, sheet_name="Productos_Sin_Stock_14", index=False)

print()
print("*** ARCHIVO GENERADO EXITOSAMENTE ***")
print(f"Nombre: {filename}")
print(r"Ubicacion: C:\Users\francisco.castaneda\almacen-pinfra")
