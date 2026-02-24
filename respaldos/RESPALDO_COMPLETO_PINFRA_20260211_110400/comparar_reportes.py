import pandas as pd

# Leer el reporte de auditoría (saltando las primeras 3 filas de encabezado)
df_auditoria = pd.read_excel("REPORTE_AUDITORIA_ALMACEN_PINFRA.xlsx", skiprows=3)
# Los encabezados ya están correctos en el archivo Excel

# Leer el reporte de inventario
df_inventario = pd.read_excel("reporte_inventario_completo_20260211_102953.xlsx")

productos_a_verificar = [
    "Aceite lustrador para madera Rojo Atomizador 3 en 1",
    "Aceite lustrador para madera Rojo Botella 3 en 1",
    "Ajax Amonia (g)",
    "Bolsa Gde 40x48",
    "Bolsa Chica 24x24",
]

print("=== COMPARACIÓN: AUDITORÍA vs INVENTARIO ===")
print(
    "Producto\t\t\tAuditoría Inv Inicial\tInventario Inv Inicial\tAuditoría Stock\tInventario Stock"
)
print("-" * 120)

for prod in productos_a_verificar:
    row_aud = df_auditoria[df_auditoria["Nombre"] == prod]
    row_inv = df_inventario[df_inventario["Nombre del Producto"] == prod]

    aud_inv_inicial = (
        row_aud["Inv_Inicial"].iloc[0] if not row_aud.empty else "NO ENCONTRADO"
    )
    inv_inv_inicial = (
        row_inv["Inventario Inicial"].iloc[0] if not row_inv.empty else "NO ENCONTRADO"
    )

    aud_stock = row_aud["Inv_Actual"].iloc[0] if not row_aud.empty else "NO ENCONTRADO"
    inv_stock = row_inv["Inventario"].iloc[0] if not row_inv.empty else "NO ENCONTRADO"

    print(
        f"{prod[:25]}\t{aud_inv_inicial}\t\t\t{inv_inv_inicial}\t\t\t{aud_stock}\t\t{inv_stock}"
    )

print("\n=== RESUMEN TOTAL ===")
# Convertir a numérico antes de sumar y excluir la fila de TOTALES
df_auditoria_sin_totales = df_auditoria[df_auditoria["SKU"] != "TOTALES"]
total_aud = pd.to_numeric(df_auditoria_sin_totales["Inv_Actual"], errors="coerce").sum()
total_inv = df_inventario["Inventario"].sum()
print(f"Total Auditoría: {total_aud}")
print(f"Total Inventario: {total_inv}")
print(f"Diferencia: {abs(total_aud - total_inv)}")

print("\n=== VERIFICACIÓN DE MICROFIBRA ===")
microfibra = ["Micro Fibra Amarilla", "Micro Fibra Azul", "Micro Fibra Verde"]
for prod in microfibra:
    row_aud = df_auditoria[df_auditoria["Nombre"] == prod]
    if not row_aud.empty:
        sku = row_aud["SKU"].iloc[0]
        inv_inicial = row_aud["Inv_Inicial"].iloc[0]
        inv_actual = row_aud["Inv_Actual"].iloc[0]
        print(f"{sku}: Inv Inicial={inv_inicial}, Stock={inv_actual}")
