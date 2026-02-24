#!/usr/bin/env python3
"""
Generar reporte ULTRA COMPLETO de respaldo - Paco 28 enero 2026
Incluye: flujo completo (solicitante, supervisor, coordinador, almacén),
totales, estadísticas, resúmenes, entregas y datos cruzados
"""
import sqlite3
import pandas as pd
from datetime import datetime

conn = sqlite3.connect(r"instance/almacen_pinfra.db")

print("=" * 70)
print("GENERANDO REPORTE ULTRA COMPLETO DE RESPALDO")
print("=" * 70)
print()

# ============================================================================
# 1. REQUISICIONES CON FLUJO COMPLETO
# ============================================================================
print("1. Requisiciones con Flujo Completo...")
query_requisiciones_flujo = """
SELECT 
    r.id as Requisicion_ID,
    r.numero as Numero_Requisicion,
    r.estado as Estado,
    r.fecha_solicitud as Fecha_Solicitud,
    r.fecha_aprobacion as Fecha_Aprobacion,
    r.fecha_entrega as Fecha_Entrega,
    r.semana as Semana,
    r.destino as Destino,
    
    -- FLUJO: Quién solicita
    r.solicitante_id as Solicitante_ID,
    us.nombre as Solicitante_Nombre,
    
    -- FLUJO: Quién supervisa/aprueba
    r.supervisor_id as Supervisor_ID,
    usup.nombre as Supervisor_Nombre,
    
    -- FLUJO: Quién coordina
    r.coordinador_id as Coordinador_ID,
    ucor.nombre as Coordinador_Nombre,
    
    -- FLUJO: Quién entrega del almacén
    r.almacen_id as Almacen_ID,
    ualm.nombre as Almacen_Nombre,
    
    -- Clasificación
    r.turno_id as Turno_ID,
    t.nombre as Turno_Nombre,
    r.area_id as Area_ID,
    a.nombre as Area_Nombre,
    r.tipo_entrega as Tipo_Entrega,
    
    -- Totales calculados
    COUNT(rd.id) as Total_Productos,
    SUM(rd.cantidad_solicitada) as Total_Cantidad_Solicitada,
    SUM(rd.cantidad_entregada) as Total_Cantidad_Entregada,
    ROUND(SUM(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Solicitado,
    ROUND(SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Entregado,
    
    r.observaciones as Observaciones,
    r.creado_en as Creado_En,
    r.actualizado_en as Actualizado_En
FROM requisiciones r
LEFT JOIN usuarios us ON r.solicitante_id = us.id
LEFT JOIN usuarios usup ON r.supervisor_id = usup.id
LEFT JOIN usuarios ucor ON r.coordinador_id = ucor.id
LEFT JOIN usuarios ualm ON r.almacen_id = ualm.id
LEFT JOIN turnos t ON r.turno_id = t.id
LEFT JOIN areas a ON r.area_id = a.id
LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
LEFT JOIN productos p ON rd.producto_id = p.id
GROUP BY r.id
ORDER BY r.id
"""
df_req_flujo = pd.read_sql_query(query_requisiciones_flujo, conn)
print(f"   {len(df_req_flujo)} requisiciones con flujo completo")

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
    
    -- Producto
    rd.producto_id as Producto_ID,
    p.sku as Producto_SKU,
    p.nombre as Producto_Nombre,
    
    -- Cantidades
    rd.cantidad_solicitada as Cantidad_Solicitada,
    rd.cantidad_entregada as Cantidad_Entregada,
    
    -- Valores
    COALESCE(p.costo_promedio, p.costo_unitario, 0) as Costo_Unitario,
    ROUND(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0), 2) as Valor_Solicitado,
    ROUND(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0), 2) as Valor_Entregado,
    
    -- Stock
    p.stock_actual as Stock_Actual,
    p.stock_minimo as Stock_Minimo,
    p.stock_maximo as Stock_Maximo,
    
    -- Info adicional
    rd.lotes_utilizados as Lotes_Utilizados,
    rd.observaciones as Observaciones_Detalle,
    rd.creado_en as Creado_En,
    rd.actualizado_en as Actualizado_En
FROM requisiciones_detalle rd
JOIN requisiciones r ON rd.requisicion_id = r.id
JOIN productos p ON rd.producto_id = p.id
ORDER BY rd.id
"""
df_detalles = pd.read_sql_query(query_detalles, conn)
print(f"   {len(df_detalles)} líneas de detalle")

# ============================================================================
# 3. ENTREGAS COMPLETAS
# ============================================================================
print("3. Entregas Completas...")
query_entregas = """
SELECT 
    e.id as Entrega_ID,
    e.requisicion_id as Requisicion_ID,
    r.numero as Numero_Requisicion,
    r.semana as Semana,
    r.destino as Destino,
    e.fecha_entrega as Fecha_Entrega,
    
    -- Quién entregó
    e.entregado_por_id as Entregado_Por_ID,
    ue.nombre as Entregado_Por_Nombre,
    
    -- Quién recibió
    e.recibido_por_id as Recibido_Por_ID,
    ur.nombre as Recibido_Por_Nombre,
    
    e.tipo_entrega as Tipo_Entrega,
    e.observaciones as Observaciones,
    e.creado_en as Creado_En
FROM entregas e
JOIN requisiciones r ON e.requisicion_id = r.id
LEFT JOIN usuarios ue ON e.entregado_por_id = ue.id
LEFT JOIN usuarios ur ON e.recibido_por_id = ur.id
ORDER BY e.id
"""
df_entregas = pd.read_sql_query(query_entregas, conn)
print(f"   {len(df_entregas)} entregas")

# ============================================================================
# 4. RESUMEN POR SEMANA
# ============================================================================
print("4. Resumen por Semana...")
query_resumen_semana = """
SELECT 
    r.semana as Semana,
    COUNT(DISTINCT r.id) as Num_Requisiciones,
    COUNT(rd.id) as Total_Lineas,
    COUNT(DISTINCT rd.producto_id) as Productos_Unicos,
    SUM(rd.cantidad_solicitada) as Total_Solicitado,
    SUM(rd.cantidad_entregada) as Total_Entregado,
    ROUND(SUM(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Solicitado,
    ROUND(SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Entregado,
    GROUP_CONCAT(DISTINCT r.destino) as Destinos,
    MIN(r.fecha_solicitud) as Primera_Fecha,
    MAX(r.fecha_solicitud) as Ultima_Fecha
FROM requisiciones r
LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
LEFT JOIN productos p ON rd.producto_id = p.id
GROUP BY r.semana
ORDER BY CASE WHEN r.semana >= 41 THEN r.semana - 100 ELSE r.semana END
"""
df_resumen_semana = pd.read_sql_query(query_resumen_semana, conn)
print(f"   {len(df_resumen_semana)} semanas")

# ============================================================================
# 5. RESUMEN POR DESTINO
# ============================================================================
print("5. Resumen por Destino...")
query_resumen_destino = """
SELECT 
    COALESCE(r.destino, '(Sin Destino)') as Destino,
    COUNT(DISTINCT r.id) as Num_Requisiciones,
    COUNT(rd.id) as Total_Lineas,
    COUNT(DISTINCT rd.producto_id) as Productos_Unicos,
    SUM(rd.cantidad_solicitada) as Total_Solicitado,
    SUM(rd.cantidad_entregada) as Total_Entregado,
    ROUND(SUM(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Solicitado,
    ROUND(SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Entregado,
    MIN(r.fecha_solicitud) as Primera_Fecha,
    MAX(r.fecha_solicitud) as Ultima_Fecha
FROM requisiciones r
LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
LEFT JOIN productos p ON rd.producto_id = p.id
GROUP BY r.destino
ORDER BY Num_Requisiciones DESC
"""
df_resumen_destino = pd.read_sql_query(query_resumen_destino, conn)
print(f"   {len(df_resumen_destino)} destinos")

# ============================================================================
# 6. RESUMEN POR SOLICITANTE
# ============================================================================
print("6. Resumen por Solicitante...")
query_resumen_solicitante = """
SELECT 
    r.solicitante_id as Solicitante_ID,
    u.nombre as Solicitante_Nombre,
    COUNT(DISTINCT r.id) as Num_Requisiciones,
    COUNT(rd.id) as Total_Lineas,
    SUM(rd.cantidad_solicitada) as Total_Solicitado,
    SUM(rd.cantidad_entregada) as Total_Entregado,
    ROUND(SUM(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Solicitado,
    ROUND(SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Entregado,
    GROUP_CONCAT(DISTINCT r.destino) as Destinos_Frecuentes
FROM requisiciones r
LEFT JOIN usuarios u ON r.solicitante_id = u.id
LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
LEFT JOIN productos p ON rd.producto_id = p.id
GROUP BY r.solicitante_id
ORDER BY Num_Requisiciones DESC
"""
df_resumen_solicitante = pd.read_sql_query(query_resumen_solicitante, conn)
print(f"   {len(df_resumen_solicitante)} solicitantes")

# ============================================================================
# 7. RESUMEN POR PRODUCTO
# ============================================================================
print("7. Resumen por Producto...")
query_resumen_producto = """
SELECT 
    p.id as Producto_ID,
    p.sku as SKU,
    p.nombre as Nombre_Producto,
    COUNT(DISTINCT rd.requisicion_id) as Num_Requisiciones,
    COUNT(rd.id) as Veces_Solicitado,
    SUM(rd.cantidad_solicitada) as Total_Solicitado,
    SUM(rd.cantidad_entregada) as Total_Entregado,
    ROUND(AVG(rd.cantidad_solicitada), 2) as Promedio_Por_Solicitud,
    p.stock_actual as Stock_Actual,
    p.stock_minimo as Stock_Minimo,
    p.stock_maximo as Stock_Maximo,
    COALESCE(p.costo_promedio, p.costo_unitario, 0) as Costo_Unitario,
    ROUND(SUM(rd.cantidad_solicitada) * COALESCE(p.costo_promedio, p.costo_unitario, 0), 2) as Valor_Total_Solicitado,
    ROUND(SUM(rd.cantidad_entregada) * COALESCE(p.costo_promedio, p.costo_unitario, 0), 2) as Valor_Total_Entregado,
    CASE 
        WHEN p.stock_actual = 0 THEN 'SIN STOCK'
        WHEN p.stock_actual <= p.stock_minimo THEN 'BAJO STOCK'
        WHEN p.stock_actual >= p.stock_maximo THEN 'EXCESO STOCK'
        ELSE 'NORMAL'
    END as Estado_Stock
FROM productos p
LEFT JOIN requisiciones_detalle rd ON p.id = rd.producto_id
GROUP BY p.id
ORDER BY Total_Solicitado DESC
"""
df_resumen_producto = pd.read_sql_query(query_resumen_producto, conn)
print(f"   {len(df_resumen_producto)} productos")

# ============================================================================
# 8. CATÁLOGO PRODUCTOS
# ============================================================================
print("8. Catálogo Productos...")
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
# 9. ÓRDENES DE COMPRA
# ============================================================================
print("9. Órdenes de Compra...")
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
# 10. USUARIOS
# ============================================================================
print("10. Usuarios...")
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
# 11. PROVEEDORES
# ============================================================================
print("11. Proveedores...")
query_proveedores = """SELECT * FROM proveedores ORDER BY id"""
df_proveedores = pd.read_sql_query(query_proveedores, conn)
print(f"   {len(df_proveedores)} proveedores")

# ============================================================================
# 12. ROLES, TURNOS, AREAS (Catálogos)
# ============================================================================
print("12. Catálogos (Roles, Turnos, Áreas)...")
df_roles = pd.read_sql_query("SELECT * FROM roles ORDER BY id", conn)
df_turnos = pd.read_sql_query("SELECT * FROM turnos ORDER BY id", conn)
df_areas = pd.read_sql_query("SELECT * FROM areas ORDER BY id", conn)
print(f"   {len(df_roles)} roles, {len(df_turnos)} turnos, {len(df_areas)} áreas")

# ============================================================================
# 13. ESTADÍSTICAS GENERALES
# ============================================================================
print("13. Generando Estadísticas...")

stats = {
    "Métrica": [
        "--- REQUISICIONES ---",
        "Total Requisiciones",
        "Requisiciones ENTREGADAS",
        "Requisiciones con Observaciones",
        "--- DETALLES ---",
        "Total Líneas de Detalle",
        "Productos Únicos Solicitados",
        "Total Cantidad Solicitada",
        "Total Cantidad Entregada",
        "Promedio Productos por Requisición",
        "--- VALORES ---",
        "Valor Total Solicitado",
        "Valor Total Entregado",
        "Promedio Valor por Requisición",
        "--- CLASIFICACIÓN ---",
        "Destinos Únicos",
        "Semanas con Actividad",
        "Solicitantes Activos",
        "--- CATÁLOGOS ---",
        "Productos en Catálogo",
        "Productos Sin Stock",
        "Productos Bajo Stock",
        "Productos Stock Normal",
        "--- OTROS ---",
        "Órdenes de Compra",
        "Usuarios en Sistema",
        "Proveedores Registrados",
        "Entregas Registradas",
        "--- FECHAS ---",
        "Primera Fecha Solicitud",
        "Última Fecha Solicitud",
    ],
    "Valor": [
        "",
        len(df_req_flujo),
        len(df_req_flujo[df_req_flujo["Estado"] == "ENTREGADA"]),
        len(
            df_req_flujo[
                df_req_flujo["Observaciones"].notna()
                & (df_req_flujo["Observaciones"] != "")
            ]
        ),
        "",
        len(df_detalles),
        df_detalles["Producto_ID"].nunique() if len(df_detalles) > 0 else 0,
        df_detalles["Cantidad_Solicitada"].sum() if len(df_detalles) > 0 else 0,
        df_detalles["Cantidad_Entregada"].sum() if len(df_detalles) > 0 else 0,
        round(len(df_detalles) / len(df_req_flujo), 2) if len(df_req_flujo) > 0 else 0,
        "",
        (
            f"${df_detalles['Valor_Solicitado'].sum():,.2f}"
            if len(df_detalles) > 0
            else "$0.00"
        ),
        (
            f"${df_detalles['Valor_Entregado'].sum():,.2f}"
            if len(df_detalles) > 0
            else "$0.00"
        ),
        (
            f"${df_detalles['Valor_Solicitado'].sum() / len(df_req_flujo):,.2f}"
            if len(df_req_flujo) > 0
            else "$0.00"
        ),
        "",
        df_req_flujo["Destino"].nunique(),
        df_req_flujo["Semana"].nunique(),
        df_req_flujo["Solicitante_ID"].nunique(),
        "",
        len(df_productos),
        len(df_productos[df_productos["Stock_Actual"] == 0]),
        len(
            df_productos[
                (df_productos["Stock_Actual"] > 0)
                & (df_productos["Stock_Actual"] <= df_productos["Stock_Minimo"])
            ]
        ),
        len(
            df_productos[
                (df_productos["Stock_Actual"] > df_productos["Stock_Minimo"])
                & (df_productos["Stock_Actual"] < df_productos["Stock_Maximo"])
            ]
        ),
        "",
        len(df_ordenes),
        len(df_usuarios),
        len(df_proveedores),
        len(df_entregas),
        "",
        df_req_flujo["Fecha_Solicitud"].min(),
        df_req_flujo["Fecha_Solicitud"].max(),
    ],
}
df_estadisticas = pd.DataFrame(stats)
print(f"   {len(df_estadisticas)} métricas")

conn.close()

# ============================================================================
# GENERAR ARCHIVO EXCEL
# ============================================================================
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"RESPALDO_ULTRA_COMPLETO_{timestamp}.xlsx"

print()
print("Generando archivo Excel con todas las hojas...")

with pd.ExcelWriter(filename, engine="openpyxl") as writer:
    df_estadisticas.to_excel(writer, sheet_name="01_ESTADISTICAS", index=False)
    df_req_flujo.to_excel(writer, sheet_name="02_Requisiciones_Flujo", index=False)
    df_detalles.to_excel(writer, sheet_name="03_Detalle_Completo", index=False)
    df_entregas.to_excel(writer, sheet_name="04_Entregas", index=False)
    df_resumen_semana.to_excel(writer, sheet_name="05_Resumen_x_Semana", index=False)
    df_resumen_destino.to_excel(writer, sheet_name="06_Resumen_x_Destino", index=False)
    df_resumen_solicitante.to_excel(
        writer, sheet_name="07_Resumen_x_Solicitante", index=False
    )
    df_resumen_producto.to_excel(
        writer, sheet_name="08_Resumen_x_Producto", index=False
    )
    df_productos.to_excel(writer, sheet_name="09_Catalogo_Productos", index=False)
    df_ordenes.to_excel(writer, sheet_name="10_Ordenes_Compra", index=False)
    df_usuarios.to_excel(writer, sheet_name="11_Usuarios", index=False)
    df_proveedores.to_excel(writer, sheet_name="12_Proveedores", index=False)

    # Catálogos adicionales
    df_roles.to_excel(writer, sheet_name="13_CAT_Roles", index=False)
    df_turnos.to_excel(writer, sheet_name="14_CAT_Turnos", index=False)
    df_areas.to_excel(writer, sheet_name="15_CAT_Areas", index=False)

print()
print("=" * 70)
print("*** RESPALDO ULTRA COMPLETO GENERADO EXITOSAMENTE ***")
print("=" * 70)
print()
print(f"📁 Archivo: {filename}")
print(f"📍 Ubicación: C:\\Users\\francisco.castaneda\\almacen-pinfra")
print()
print("=" * 70)
print("CONTENIDO DEL RESPALDO (15 hojas)")
print("=" * 70)
print()
print(f"  01. ESTADISTICAS           - {len(df_estadisticas)} métricas generales")
print(
    f"  02. Requisiciones_Flujo    - {len(df_req_flujo)} requisiciones con flujo completo"
)
print(f"  03. Detalle_Completo       - {len(df_detalles)} líneas de detalle")
print(f"  04. Entregas               - {len(df_entregas)} entregas registradas")
print(f"  05. Resumen_x_Semana       - {len(df_resumen_semana)} semanas")
print(f"  06. Resumen_x_Destino      - {len(df_resumen_destino)} destinos")
print(f"  07. Resumen_x_Solicitante  - {len(df_resumen_solicitante)} solicitantes")
print(f"  08. Resumen_x_Producto     - {len(df_resumen_producto)} productos")
print(f"  09. Catalogo_Productos     - {len(df_productos)} productos")
print(f"  10. Ordenes_Compra         - {len(df_ordenes)} órdenes")
print(f"  11. Usuarios               - {len(df_usuarios)} usuarios")
print(f"  12. Proveedores            - {len(df_proveedores)} proveedores")
print(f"  13. CAT_Roles              - {len(df_roles)} roles")
print(f"  14. CAT_Turnos             - {len(df_turnos)} turnos")
print(f"  15. CAT_Areas              - {len(df_areas)} áreas")
print()
print("=" * 70)
print("FLUJO COMPLETO INCLUIDO EN REQUISICIONES")
print("=" * 70)
print()
print("✅ Solicitante (quién pide) - ID y Nombre")
print("✅ Supervisor (quién aprueba) - ID y Nombre")
print("✅ Coordinador (quién coordina) - ID y Nombre")
print("✅ Almacén (quién entrega) - ID y Nombre")
print("✅ Turno y Área de la requisición")
print("✅ Fecha solicitud, aprobación y entrega")
print("✅ Tipo de entrega")
print("✅ Entregas con entregado_por y recibido_por")
print()
print("=" * 70)
print("RESÚMENES Y ANÁLISIS INCLUIDOS")
print("=" * 70)
print()
print("📊 Resumen por Semana - movimientos semanales")
print("📊 Resumen por Destino - distribución por área")
print("📊 Resumen por Solicitante - quién pide más")
print("📊 Resumen por Producto - productos más solicitados")
print("📊 Estado de Stock - productos sin/bajo/normal stock")
print()
