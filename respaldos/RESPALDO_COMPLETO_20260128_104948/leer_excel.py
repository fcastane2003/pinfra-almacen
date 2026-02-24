import pandas as pd
import sqlite3

# Leer el Excel
df = pd.read_excel("Archivos Compartidos/Inventario_COMPLETO.xlsx", header=0)

# Las columnas correctas son:
# SKU, Producto, Stock Actual, inicial, REQ-Entre, OC-INICIAL, ENTREGADO, DISPONIBLE, Stock REAL

# Renombrar columnas
df.columns = [
    "SKU",
    "Producto",
    "Stock_Actual",
    "inicial",
    "REQ_Entre",
    "OC_INICIAL",
    "ENTREGADO",
    "DISPONIBLE",
    "Stock_REAL",
]

# Remover la última fila que tiene totales
df = df[:-1].copy()

# Mostrar primeros datos
print("DATOS DEL EXCEL - PRIMEROS 10 PRODUCTOS:")
print(
    df[["SKU", "Producto", "OC_INICIAL", "REQ_Entre", "ENTREGADO", "Stock_REAL"]]
    .head(10)
    .to_string()
)

print("\n\nPRODUCTO-008 (Bolsa):")
prod_008 = df[df["SKU"] == "PROD-008"].iloc[0]
print(f"SKU: {prod_008['SKU']}")
print(
    f"OC_INICIAL (correcto): {int(prod_008['OC_INICIAL']) if pd.notna(prod_008['OC_INICIAL']) else 'NaN'}"
)
print(
    f"REQ_Entre: {int(prod_008['REQ_Entre']) if pd.notna(prod_008['REQ_Entre']) else 'NaN'}"
)
print(
    f"ENTREGADO: {int(prod_008['ENTREGADO']) if pd.notna(prod_008['ENTREGADO']) else 'NaN'}"
)
print(
    f"Stock_REAL (correcto): {int(prod_008['Stock_REAL']) if pd.notna(prod_008['Stock_REAL']) else 'NaN'}"
)
oc_val = int(prod_008["OC_INICIAL"]) if pd.notna(prod_008["OC_INICIAL"]) else 0
ent_val = int(prod_008["ENTREGADO"]) if pd.notna(prod_008["ENTREGADO"]) else 0
print(f"\nFórmula: {oc_val} - {ent_val} = {oc_val - ent_val}")

print("\n\nRESUMEN DE DATOS:")
print(f"Total de productos: {len(df)}")
print(f"OC_INICIAL faltantes: {df['OC_INICIAL'].isna().sum()}")
print(f"Stock_REAL faltantes: {df['Stock_REAL'].isna().sum()}")

# Guardar datos limpios en CSV para procesamiento
df_clean = df[
    ["SKU", "Producto", "OC_INICIAL", "REQ_Entre", "ENTREGADO", "Stock_REAL"]
].copy()
df_clean.to_csv("datos_correccion.csv", index=False)
print("\n✓ Datos guardados en datos_correccion.csv")
