import pandas as pd
import sqlite3

# Leer el reporte de auditoría correctamente
df_auditoria = pd.read_excel("REPORTE_AUDITORIA_ALMACEN_PINFRA.xlsx", header=3)
df_auditoria = df_auditoria.dropna(subset=["SKU"])  # Eliminar filas vacías
df_auditoria = df_auditoria[
    df_auditoria["SKU"] != "TOTALES"
]  # Eliminar fila de totales

print("=== COMPARACIÓN DETALLADA ===")
print(f"Productos en auditoría: {len(df_auditoria)}")

# Leer mi último reporte
df_mio = pd.read_excel("reporte_inventario_completo_20260211_010632.xlsx")

print(f"Productos en mi reporte: {len(df_mio)}")

# Comparar algunos productos específicos
print("\n=== COMPARACIÓN DE PRIMEROS 5 PRODUCTOS ===")
for i in range(min(5, len(df_auditoria), len(df_mio))):
    sku_aud = df_auditoria.iloc[i]["SKU"]
    sku_mio = df_mio.iloc[i]["SKU"]

    print(f"\nProducto {i+1}: {sku_aud}")
    print(
        f"  Auditoría - Inventario Inicial: {df_auditoria.iloc[i]['Inventario Inicial']}"
    )
    print(
        f"  Mi reporte - Inventario Inicial: {df_mio[df_mio['SKU'] == sku_aud]['Inventario Inicial'].values[0] if sku_aud in df_mio['SKU'].values else 'NO ENCONTRADO'}"
    )

    print(f"  Auditoría - Uds en Factura: {df_auditoria.iloc[i]['Uds en Factura']}")
    print(
        f"  Mi reporte - unidades en la factura: {df_mio[df_mio['SKU'] == sku_aud]['unidades en la factura'].values[0] if sku_aud in df_mio['SKU'].values else 'NO ENCONTRADO'}"
    )

# Verificar qué está calculando exactamente el reporte de auditoría
print("\n=== ANÁLISIS DE LÓGICA DEL REPORTE DE AUDITORÍA ===")

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Verificar un producto específico
producto_ejemplo = "PROD-001"
cursor.execute("SELECT id FROM productos WHERE sku = ?", (producto_ejemplo,))
prod_id = cursor.fetchone()

if prod_id:
    prod_id = prod_id[0]

    # Ver todos los movimientos de este producto
    cursor.execute(
        """
    SELECT tipo, referencia_tipo, referencia_id, cantidad, fecha
    FROM movimientos_inventario
    WHERE producto_id = ?
    ORDER BY fecha
    """,
        (prod_id,),
    )

    movimientos = cursor.fetchall()
    print(f"\nMovimientos de {producto_ejemplo} (ID: {prod_id}):")
    for mov in movimientos:
        print(f"  {mov[0]} {mov[1]} {mov[2]}: {mov[3]} ({mov[4]})")

    # Comparar cálculos
    inventario_inicial = sum(
        mov[3] for mov in movimientos if mov[0] == "INVENTARIO_INICIAL"
    )
    entradas_factura = sum(
        mov[3] for mov in movimientos if mov[0] == "ENTRADA" and mov[1] == "factura"
    )
    salidas_requisicion = sum(
        mov[3] for mov in movimientos if mov[0] == "SALIDA" and mov[1] == "requisicion"
    )

    print("\nCálculos para PROD-001:")
    print(f"  Inventario Inicial (mi cálculo): {inventario_inicial}")
    print(f"  Entradas por factura (mi cálculo): {entradas_factura}")
    print(f"  Salidas por requisición (mi cálculo): {salidas_requisicion}")

    # Ver qué tiene el reporte de auditoría para este producto
    aud_datos = df_auditoria[df_auditoria["SKU"] == producto_ejemplo]
    if not aud_datos.empty:
        print(
            f"  Inventario Inicial (auditoría): {aud_datos['Inventario Inicial'].values[0]}"
        )
        print(f"  Uds en Factura (auditoría): {aud_datos['Uds en Factura'].values[0]}")

conn.close()
