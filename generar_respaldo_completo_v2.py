#!/usr/bin/env python3
"""
Generar reporte COMPLETO AMPLIADO de respaldo - Paco 28 enero 2026
Incluye: totales por requisición, estadísticas, resúmenes y datos cruzados
"""
import sqlite3
import pandas as pd
from datetime import datetime

conn = sqlite3.connect(r"instance/almacen_pinfra.db")

print("=" * 70)
print("GENERANDO REPORTE COMPLETO AMPLIADO DE RESPALDO")
print("=" * 70)
print()

# ============================================================================
# 1. REQUISICIONES CON TOTALES (Hoja principal mejorada)
# ============================================================================
print("1. Requisiciones con Totales...")
query_requisiciones_completas = """
SELECT 
    r.id as Requisicion_ID,
    r.numero as Numero_Requisicion,
    r.estado as Estado,
    r.fecha_solicitud as Fecha_Solicitud,
    r.fecha_entrega as Fecha_Entrega,
    r.semana as Semana,
    r.destino as Destino,
    r.observaciones as Observaciones,
    COUNT(rd.id) as Total_Productos,
    SUM(rd.cantidad_solicitada) as Total_Cantidad_Solicitada,
    SUM(rd.cantidad_entregada) as Total_Cantidad_Entregada,
    ROUND(SUM(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Estimado_Solicitado,
    ROUND(SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Estimado_Entregado,
    GROUP_CONCAT(DISTINCT p.nombre) as Lista_Productos,
    r.creado_en as Creado_En,
    r.actualizado_en as Actualizado_En
FROM requisiciones r
LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
LEFT JOIN productos p ON rd.producto_id = p.id
GROUP BY r.id
ORDER BY r.id
"""
df_req_completas = pd.read_sql_query(query_requisiciones_completas, conn)
print(f"   {len(df_req_completas)} registros con totales calculados")

# ============================================================================
# 2. REQUISICIONES DETALLE COMPLETO
# ============================================================================
print("2. Requisiciones Detalle Completo...")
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
    COALESCE(p.costo_promedio, p.costo_unitario, 0) as Costo_Unitario,
    ROUND(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0), 2) as Valor_Solicitado,
    ROUND(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0), 2) as Valor_Entregado,
    p.stock_actual as Stock_Actual_Producto,
    p.stock_minimo as Stock_Minimo,
    p.stock_maximo as Stock_Maximo,
    rd.lotes_utilizados as Lotes_Utilizados,
    rd.observaciones as Observaciones_Detalle,
    rd.creado_en as Detalle_Creado_En,
    rd.actualizado_en as Detalle_Actualizado_En
FROM requisiciones_detalle rd
JOIN requisiciones r ON rd.requisicion_id = r.id
JOIN productos p ON rd.producto_id = p.id
ORDER BY rd.id
"""
df_detalles = pd.read_sql_query(query_detalles, conn)
print(f"   {len(df_detalles)} registros con costos y valores")

# ============================================================================
# 3. RESUMEN POR SEMANA
# ============================================================================
print("3. Resumen por Semana...")
query_resumen_semana = """
SELECT 
    r.semana as Semana,
    COUNT(DISTINCT r.id) as Num_Requisiciones,
    COUNT(rd.id) as Total_Productos,
    SUM(rd.cantidad_solicitada) as Total_Cantidad_Solicitada,
    SUM(rd.cantidad_entregada) as Total_Cantidad_Entregada,
    ROUND(SUM(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Total_Solicitado,
    ROUND(SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Total_Entregado,
    GROUP_CONCAT(DISTINCT r.destino) as Destinos
FROM requisiciones r
LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
LEFT JOIN productos p ON rd.producto_id = p.id
GROUP BY r.semana
ORDER BY 
    CASE 
        WHEN r.semana >= 41 THEN r.semana - 100  -- Semanas 41-52 van primero (Oct-Dic 2025)
        ELSE r.semana  -- Semanas 1-x van después (Ene 2026)
    END
"""
df_resumen_semana = pd.read_sql_query(query_resumen_semana, conn)
print(f"   {len(df_resumen_semana)} semanas analizadas")

# ============================================================================
# 4. RESUMEN POR DESTINO
# ============================================================================
print("4. Resumen por Destino...")
query_resumen_destino = """
SELECT 
    COALESCE(r.destino, '(Sin Destino)') as Destino,
    COUNT(DISTINCT r.id) as Num_Requisiciones,
    COUNT(rd.id) as Total_Productos,
    SUM(rd.cantidad_solicitada) as Total_Cantidad_Solicitada,
    SUM(rd.cantidad_entregada) as Total_Cantidad_Entregada,
    ROUND(SUM(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Total_Solicitado,
    ROUND(SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Total_Entregado,
    MIN(r.fecha_solicitud) as Primera_Fecha,
    MAX(r.fecha_solicitud) as Ultima_Fecha
FROM requisiciones r
LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
LEFT JOIN productos p ON rd.producto_id = p.id
GROUP BY r.destino
ORDER BY Num_Requisiciones DESC
"""
df_resumen_destino = pd.read_sql_query(query_resumen_destino, conn)
print(f"   {len(df_resumen_destino)} destinos analizados")

# ============================================================================
# 5. RESUMEN POR PRODUCTO (TOP movimientos)
# ============================================================================
print("5. Resumen por Producto...")
query_resumen_producto = """
SELECT 
    p.id as Producto_ID,
    p.sku as SKU,
    p.nombre as Nombre_Producto,
    COUNT(DISTINCT rd.requisicion_id) as Num_Requisiciones,
    COUNT(rd.id) as Veces_Solicitado,
    SUM(rd.cantidad_solicitada) as Total_Cantidad_Solicitada,
    SUM(rd.cantidad_entregada) as Total_Cantidad_Entregada,
    ROUND(AVG(rd.cantidad_solicitada), 2) as Promedio_Por_Solicitud,
    p.stock_actual as Stock_Actual,
    p.stock_minimo as Stock_Minimo,
    p.stock_maximo as Stock_Maximo,
    COALESCE(p.costo_promedio, p.costo_unitario, 0) as Costo_Unitario,
    ROUND(SUM(rd.cantidad_solicitada) * COALESCE(p.costo_promedio, p.costo_unitario, 0), 2) as Valor_Total_Solicitado,
    CASE 
        WHEN p.stock_actual <= p.stock_minimo THEN 'BAJO STOCK'
        WHEN p.stock_actual >= p.stock_maximo THEN 'EXCESO STOCK'
        ELSE 'NORMAL'
    END as Estado_Stock
FROM productos p
LEFT JOIN requisiciones_detalle rd ON p.id = rd.producto_id
GROUP BY p.id
ORDER BY Total_Cantidad_Solicitada DESC
"""
df_resumen_producto = pd.read_sql_query(query_resumen_producto, conn)
print(f"   {len(df_resumen_producto)} productos analizados")

# ============================================================================
# 6. PRODUCTOS COMPLETOS
# ============================================================================
print("6. Productos Completos...")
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
    CASE 
        WHEN p.stock_actual = 0 THEN 'SIN STOCK'
        WHEN p.stock_actual <= p.stock_minimo THEN 'BAJO STOCK'
        WHEN p.stock_actual >= p.stock_maximo THEN 'EXCESO STOCK'
        ELSE 'NORMAL'
    END as Estado_Stock,
    p.activo as Activo,
    m.nombre as Marca,
    cp.nombre as Categoria,
    um.nombre as Unidad_Medida,
    p.creado_en as Creado_En,
    p.actualizado_en as Actualizado_En
FROM productos p
LEFT JOIN marcas m ON p.marca_id = m.id
LEFT JOIN categorias_productos cp ON p.categoria_id = cp.id
LEFT JOIN unidades_medida um ON p.unidad_medida_id = um.id
ORDER BY p.id
"""
df_productos = pd.read_sql_query(query_productos, conn)
print(f"   {len(df_productos)} productos")

# ============================================================================
# 7. ORDENES DE COMPRA
# ============================================================================
print("7. Ordenes de Compra...")
query_ordenes = """
SELECT 
    oc.id as OC_ID,
    oc.numero as Numero_OC,
    oc.estado as Estado,
    oc.fecha_creacion as Fecha_Creacion,
    oc.total as Total,
    oc.observaciones as Observaciones,
    pr.nombre as Proveedor
FROM ordenes_compra oc
LEFT JOIN proveedores pr ON oc.proveedor_id = pr.id
ORDER BY oc.id
"""
df_ordenes = pd.read_sql_query(query_ordenes, conn)
print(f"   {len(df_ordenes)} órdenes")

# ============================================================================
# 8. USUARIOS
# ============================================================================
print("8. Usuarios...")
query_usuarios = """
SELECT 
    u.id as Usuario_ID,
    u.codigo as Codigo,
    u.nombre as Nombre,
    u.email as Email,
    u.username as Username,
    u.rol_id as Rol_ID,
    r.nombre as Rol_Nombre,
    u.activo as Activo
FROM usuarios u
LEFT JOIN roles r ON u.rol_id = r.id
ORDER BY u.id
"""
df_usuarios = pd.read_sql_query(query_usuarios, conn)
print(f"   {len(df_usuarios)} usuarios")

# ============================================================================
# 9. PROVEEDORES
# ============================================================================
print("9. Proveedores...")
query_proveedores = """
SELECT * FROM proveedores ORDER BY id
"""
df_proveedores = pd.read_sql_query(query_proveedores, conn)
print(f"   {len(df_proveedores)} proveedores")

# ============================================================================
# 10. ESTADÍSTICAS GENERALES
# ============================================================================
print("10. Generando Estadísticas...")

# Calcular estadísticas
stats = {
    "Métrica": [
        "Total Requisiciones",
        "Total Productos en Detalle",
        "Productos Únicos Solicitados",
        "Requisiciones ENTREGADAS",
        "Requisiciones con Observaciones",
        "Total Cantidad Solicitada",
        "Total Cantidad Entregada",
        "Valor Total Estimado Solicitado",
        "Valor Total Estimado Entregado",
        "Promedio Productos por Requisición",
        "Destinos Únicos",
        "Semanas con Actividad",
        "Primera Fecha Solicitud",
        "Última Fecha Solicitud",
        "Productos en Catálogo",
        "Productos Sin Stock",
        "Productos Bajo Stock",
        "Órdenes de Compra",
        "Usuarios en Sistema",
        "Proveedores Registrados",
    ],
    "Valor": [
        len(df_req_completas),
        len(df_detalles),
        df_detalles["Producto_ID"].nunique() if len(df_detalles) > 0 else 0,
        len(df_req_completas[df_req_completas["Estado"] == "ENTREGADA"]),
        len(
            df_req_completas[
                df_req_completas["Observaciones"].notna()
                & (df_req_completas["Observaciones"] != "")
            ]
        ),
        df_detalles["Cantidad_Solicitada"].sum() if len(df_detalles) > 0 else 0,
        df_detalles["Cantidad_Entregada"].sum() if len(df_detalles) > 0 else 0,
        df_detalles["Valor_Solicitado"].sum() if len(df_detalles) > 0 else 0,
        df_detalles["Valor_Entregado"].sum() if len(df_detalles) > 0 else 0,
        (
            round(len(df_detalles) / len(df_req_completas), 2)
            if len(df_req_completas) > 0
            else 0
        ),
        df_req_completas["Destino"].nunique(),
        df_req_completas["Semana"].nunique(),
        df_req_completas["Fecha_Solicitud"].min(),
        df_req_completas["Fecha_Solicitud"].max(),
        len(df_productos),
        len(df_productos[df_productos["Stock_Actual"] == 0]),
        len(
            df_productos[
                (df_productos["Stock_Actual"] > 0)
                & (df_productos["Stock_Actual"] <= df_productos["Stock_Minimo"])
            ]
        ),
        len(df_ordenes),
        len(df_usuarios),
        len(df_proveedores),
    ],
}
df_estadisticas = pd.DataFrame(stats)
print(f"   {len(df_estadisticas)} métricas calculadas")

conn.close()

# ============================================================================
# GENERAR ARCHIVO EXCEL
# ============================================================================
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"RESPALDO_COMPLETO_AMPLIADO_{timestamp}.xlsx"

print()
print("Generando archivo Excel con múltiples hojas...")

with pd.ExcelWriter(filename, engine="openpyxl") as writer:
    # Hoja 1: Estadísticas generales (primero para tener visión general)
    df_estadisticas.to_excel(writer, sheet_name="ESTADISTICAS", index=False)

    # Hoja 2: Requisiciones con totales
    df_req_completas.to_excel(writer, sheet_name="Requisiciones_Totales", index=False)

    # Hoja 3: Detalle completo
    df_detalles.to_excel(writer, sheet_name="Detalle_Completo", index=False)

    # Hoja 4: Resumen por semana
    df_resumen_semana.to_excel(writer, sheet_name="Resumen_x_Semana", index=False)

    # Hoja 5: Resumen por destino
    df_resumen_destino.to_excel(writer, sheet_name="Resumen_x_Destino", index=False)

    # Hoja 6: Resumen por producto
    df_resumen_producto.to_excel(writer, sheet_name="Resumen_x_Producto", index=False)

    # Hoja 7: Catálogo de productos
    df_productos.to_excel(writer, sheet_name="Catalogo_Productos", index=False)

    # Hoja 8: Órdenes de compra
    df_ordenes.to_excel(writer, sheet_name="Ordenes_Compra", index=False)

    # Hoja 9: Usuarios
    df_usuarios.to_excel(writer, sheet_name="Usuarios", index=False)

    # Hoja 10: Proveedores
    df_proveedores.to_excel(writer, sheet_name="Proveedores", index=False)

print()
print("=" * 70)
print("*** RESPALDO COMPLETO AMPLIADO GENERADO EXITOSAMENTE ***")
print("=" * 70)
print()
print(f"📁 Archivo: {filename}")
print(f"📍 Ubicación: C:\\Users\\francisco.castaneda\\almacen-pinfra")
print()
print("=" * 70)
print("CONTENIDO DEL RESPALDO (10 hojas)")
print("=" * 70)
print()
print(f"  1. ESTADISTICAS         - {len(df_estadisticas)} métricas generales")
print(f"  2. Requisiciones_Totales - {len(df_req_completas)} requisiciones con totales")
print(f"  3. Detalle_Completo      - {len(df_detalles)} líneas de detalle")
print(f"  4. Resumen_x_Semana      - {len(df_resumen_semana)} semanas")
print(f"  5. Resumen_x_Destino     - {len(df_resumen_destino)} destinos")
print(f"  6. Resumen_x_Producto    - {len(df_resumen_producto)} productos")
print(f"  7. Catalogo_Productos    - {len(df_productos)} productos")
print(f"  8. Ordenes_Compra        - {len(df_ordenes)} órdenes")
print(f"  9. Usuarios              - {len(df_usuarios)} usuarios")
print(f" 10. Proveedores           - {len(df_proveedores)} proveedores")
print()
print("=" * 70)
print("INFORMACIÓN ADICIONAL INCLUIDA")
print("=" * 70)
print()
print("✅ Total de productos por requisición")
print("✅ Cantidades solicitadas vs entregadas")
print("✅ Valores estimados (costo × cantidad)")
print("✅ Lista de productos en cada requisición")
print("✅ Resumen semanal de movimientos")
print("✅ Resumen por destino")
print("✅ Análisis de movimiento por producto")
print("✅ Estado de stock (Normal/Bajo/Exceso/Sin)")
print("✅ Marcas, categorías y unidades de medida")
print("✅ Roles de usuario")
print()
