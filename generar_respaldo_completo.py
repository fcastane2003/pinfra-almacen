#!/usr/bin/env python3
"""
Generar reporte COMPLETO de respaldo - Paco 28 enero 2026
"""
import sqlite3
import pandas as pd
from datetime import datetime

conn = sqlite3.connect(r"instance/almacen_pinfra.db")

print("=" * 60)
print("GENERANDO REPORTE COMPLETO DE RESPALDO")
print("=" * 60)
print()

# 1. REQUISICIONES COMPLETAS
print("1. Requisiciones...")
query_requisiciones = """
SELECT 
    r.id as Requisicion_ID,
    r.numero as Numero_Requisicion,
    r.estado as Estado,
    r.fecha_solicitud as Fecha_Solicitud,
    r.fecha_entrega as Fecha_Entrega,
    r.semana as Semana,
    r.destino as Destino,
    r.observaciones as Observaciones,
    r.creado_en as Creado_En,
    r.actualizado_en as Actualizado_En
FROM requisiciones r
ORDER BY r.id
"""
df_requisiciones = pd.read_sql_query(query_requisiciones, conn)
print(f"   {len(df_requisiciones)} registros")

# 2. REQUISICIONES DETALLE
print("2. Requisiciones Detalle...")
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
    r.observaciones as Observaciones_Req,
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
print(f"   {len(df_detalles)} registros")

# 3. PRODUCTOS
print("3. Productos...")
query_productos = """
SELECT 
    p.id as Producto_ID,
    p.sku as SKU,
    p.nombre as Nombre,
    p.descripcion as Descripcion,
    p.stock_actual as Stock_Actual,
    p.stock_minimo as Stock_Minimo,
    p.stock_maximo as Stock_Maximo,
    p.costo_promedio as Costo_Promedio,
    p.costo_unitario as Costo_Unitario,
    p.activo as Activo
FROM productos p
ORDER BY p.id
"""
df_productos = pd.read_sql_query(query_productos, conn)
print(f"   {len(df_productos)} registros")

# 4. ORDENES DE COMPRA
print("4. Ordenes de Compra...")
query_ordenes = """
SELECT 
    oc.id as OC_ID,
    oc.numero as Numero_OC,
    oc.estado as Estado,
    oc.fecha_creacion as Fecha_Creacion,
    oc.total as Total,
    oc.observaciones as Observaciones
FROM ordenes_compra oc
ORDER BY oc.id
"""
df_ordenes = pd.read_sql_query(query_ordenes, conn)
print(f"   {len(df_ordenes)} registros")

# 5. USUARIOS
print("5. Usuarios...")
query_usuarios = """
SELECT 
    u.id as Usuario_ID,
    u.codigo as Codigo,
    u.nombre as Nombre,
    u.email as Email,
    u.username as Username,
    u.rol_id as Rol_ID,
    u.activo as Activo
FROM usuarios u
ORDER BY u.id
"""
df_usuarios = pd.read_sql_query(query_usuarios, conn)
print(f"   {len(df_usuarios)} registros")

# 6. PROVEEDORES
print("6. Proveedores...")
query_proveedores = """
SELECT * FROM proveedores ORDER BY id
"""
df_proveedores = pd.read_sql_query(query_proveedores, conn)
print(f"   {len(df_proveedores)} registros")

conn.close()

# Crear archivo Excel con todas las hojas
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"RESPALDO_COMPLETO_SISTEMA_{timestamp}.xlsx"

print()
print("Generando archivo Excel...")

with pd.ExcelWriter(filename, engine="openpyxl") as writer:
    df_requisiciones.to_excel(writer, sheet_name="Requisiciones_106", index=False)
    df_detalles.to_excel(writer, sheet_name="Req_Detalle_591", index=False)
    df_productos.to_excel(writer, sheet_name="Productos_104", index=False)
    df_ordenes.to_excel(writer, sheet_name="Ordenes_Compra", index=False)
    df_usuarios.to_excel(writer, sheet_name="Usuarios", index=False)
    df_proveedores.to_excel(writer, sheet_name="Proveedores", index=False)

print()
print("=" * 60)
print("*** RESPALDO COMPLETO GENERADO EXITOSAMENTE ***")
print("=" * 60)
print(f"Archivo: {filename}")
print(r"Ubicacion: C:\Users\francisco.castaneda\almacen-pinfra")
print()
print("Contenido del respaldo:")
print(f"  - Requisiciones: {len(df_requisiciones)}")
print(f"  - Req Detalle: {len(df_detalles)}")
print(f"  - Productos: {len(df_productos)}")
print(f"  - Ordenes Compra: {len(df_ordenes)}")
print(f"  - Usuarios: {len(df_usuarios)}")
print(f"  - Proveedores: {len(df_proveedores)}")
