import pandas as pd
import sqlite3

# Leer el reporte de auditoría
column_names = [
    "SKU",
    "Nombre del Producto",
    "Inventario Inicial",
    "Órdenes de Compra",
    "Uds en OC",
    "Factura",
    "Uds en Factura",
    "Núm. Requisiciones",
    "Uds Solicitadas",
    "Uds Entregadas",
    "Inventario Actual",
]
auditoria_df = pd.read_excel(
    "REPORTE_AUDITORIA_ALMACEN_PINFRA.xlsx", skiprows=3, names=column_names
)

# Obtener datos de mi base de datos (con la corrección de Uds Solicitadas)
conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

query = """
SELECT
    p.sku as "SKU",
    p.nombre as "Nombre",

    -- Inventario Inicial (subconsulta)
    COALESCE((
        SELECT SUM(cantidad)
        FROM movimientos_inventario
        WHERE producto_id = p.id AND tipo = 'INVENTARIO_INICIAL'
    ), 0) as "Inventario Inicial",

    -- Órdenes de Compra (subconsulta)
    COALESCE((
        SELECT COUNT(DISTINCT referencia_id)
        FROM movimientos_inventario
        WHERE producto_id = p.id AND tipo = 'ENTRADA' AND referencia_tipo = 'orden_compra'
    ), 0) as "Órdenes de Compra",

    -- Unidades en Órdenes de Compra (subconsulta)
    COALESCE((
        SELECT SUM(cantidad)
        FROM movimientos_inventario
        WHERE producto_id = p.id AND tipo = 'ENTRADA' AND referencia_tipo = 'orden_compra'
    ), 0) as "Uds en OC",

    -- Número de Facturas (subconsulta)
    COALESCE((
        SELECT COUNT(DISTINCT referencia_id)
        FROM movimientos_inventario
        WHERE producto_id = p.id AND tipo = 'ENTRADA' AND referencia_tipo = 'factura'
    ), 0) as "Factura",

    -- Unidades en Facturas (subconsulta)
    COALESCE((
        SELECT SUM(cantidad)
        FROM movimientos_inventario
        WHERE producto_id = p.id AND tipo = 'ENTRADA' AND referencia_tipo = 'factura'
    ), 0) as "Uds en Factura",

    -- Número de Requisiciones (subconsulta)
    COALESCE((
        SELECT COUNT(DISTINCT r.id)
        FROM requisiciones r
        JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
        WHERE rd.producto_id = p.id
    ), 0) as "Número de Requisiciones",

    -- Unidades solicitadas en requisiciones (CORREGIDO)
    COALESCE((
        SELECT SUM(cantidad_solicitada)
        FROM requisiciones_detalle
        WHERE producto_id = p.id
    ), 0) as "Unidades solicitadas en las requisiciones",

    -- Unidades entregadas en requisiciones (subconsulta)
    COALESCE((
        SELECT SUM(cantidad_entregada)
        FROM requisiciones_detalle
        WHERE producto_id = p.id
    ), 0) as "Unidades entregadas en las requisiciones",

    -- Inventario Final (diferentes opciones para comparar)
    p.stock_actual as "Inventario (stock_actual)",
    COALESCE((
        SELECT SUM(cantidad)
        FROM movimientos_inventario
        WHERE producto_id = p.id AND tipo = 'INVENTARIO_INICIAL'
    ), 0) + COALESCE((
        SELECT SUM(cantidad)
        FROM movimientos_inventario
        WHERE producto_id = p.id AND tipo = 'ENTRADA'
    ), 0) - COALESCE((
        SELECT SUM(cantidad)
        FROM movimientos_inventario
        WHERE producto_id = p.id AND tipo = 'SALIDA'
    ), 0) as "Inventario (calculado)"

FROM productos p
WHERE p.activo = 1
ORDER BY p.sku
"""

cursor.execute(query)
resultados = cursor.fetchall()
columnas = [desc[0] for desc in cursor.description]
mi_df = pd.DataFrame(resultados, columns=columnas)
conn.close()

print("=== COMPARACIÓN PRODUCTO POR PRODUCTO ===")
print(f"Productos en auditoría: {len(auditoria_df)}")
print(f"Productos en mi reporte: {len(mi_df)}")

# Merge para comparar
merged = pd.merge(auditoria_df, mi_df, on="SKU", suffixes=("_aud", "_mi"), how="outer")

# Comparar columnas clave
columnas_comparar = [
    ("Inventario Inicial", "Inventario Inicial"),
    ("Uds en Factura", "Uds en Factura"),
    (
        "Unidades solicitadas en las requisiciones",
        "Unidades solicitadas en las requisiciones",
    ),
    (
        "Unidades entregadas en las requisiciones",
        "Unidades entregadas en las requisiciones",
    ),
    ("Inventario Actual", "Inventario (stock_actual)"),
    ("Inventario Actual", "Inventario (calculado)"),
]

print("\n=== DIFERENCIAS DETALLADAS ===")
for col_aud, col_mi in columnas_comparar:
    if col_aud in merged.columns and col_mi in merged.columns:
        merged[f"diff_{col_aud}"] = merged[f"{col_aud}"] - merged[col_mi]
        diff_count = (merged[f"diff_{col_aud}"] != 0).sum()
        if diff_count > 0:
            print(f"\n{col_aud}: {diff_count} productos con diferencias")
            diff_products = merged[merged[f"diff_{col_aud}"] != 0][
                ["SKU", "Nombre del Producto", col_aud, col_mi, f"diff_{col_aud}"]
            ].head(5)
            for _, row in diff_products.iterrows():
                print(
                    f"  {row['SKU']} ({row['Nombre del Producto']}): Aud={row[col_aud]}, Mi={row[col_mi]}, Diff={row[f'diff_{col_aud}']}"
                )

# Resumen final
print(
    """
=== RESUMEN FINAL ==="""
)
total_aud = merged["Inventario Actual"].sum()
total_stock = merged["Inventario (stock_actual)"].sum()
total_calc = merged["Inventario (calculado)"].sum()

print(f"Total Inventario Actual (Auditoría): {total_aud}")
print(f"Total Inventario (stock_actual): {total_stock}")
print(f"Total Inventario (calculado): {total_calc}")
print(f"Diferencia con stock_actual: {abs(total_aud - total_stock)}")
print(f"Diferencia con calculado: {abs(total_aud - total_calc)}")
