import pandas as pd
import sqlite3

# Leer el Excel saltando la fila de encabezado
df = pd.read_excel("Archivos Compartidos/Inventario_COMPLETO.xlsx", header=1)

# Renombrar columnas correctamente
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

# Remover filas con NaN en SKU
df = df[df["SKU"].notna()].copy()

# Remover la última fila de totales
df = df[df["SKU"] != "NaN"].copy()

# Convertir columnas numéricas
numeric_cols = ["OC_INICIAL", "REQ_Entre", "ENTREGADO", "Stock_REAL"]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Mostrar info
print("=" * 100)
print("DATOS DEL EXCEL - CONTEO FÍSICO CORRECTO")
print("=" * 100)
print(f"\nTotal de productos: {len(df)}\n")

print("PRIMEROS 10 PRODUCTOS:")
print(
    df[["SKU", "Producto", "OC_INICIAL", "REQ_Entre", "ENTREGADO", "Stock_REAL"]]
    .head(10)
    .to_string()
)

print("\n\nPRODUCTO-008 (TU EJEMPLO):")
prod_008 = df[df["SKU"] == "PROD-008"].iloc[0]
print(f"SKU: {prod_008['SKU']}")
print(f"Producto: {prod_008['Producto']}")
print(f"OC_INICIAL (Excel): {int(prod_008['OC_INICIAL'])}")
print(f"ENTREGADO (conteo): {int(prod_008['ENTREGADO'])}")
print(f"Stock_REAL (conteo físico): {int(prod_008['Stock_REAL'])}")

# Guardar datos
df.to_csv("datos_correccion.csv", index=False)
print("\n✓ Datos guardados en datos_correccion.csv")
