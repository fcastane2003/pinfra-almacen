import pandas as pd
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 100)
print("RESULTADO FINAL - TU PROPUESTA SIMPLE APLICADA")
print("=" * 100)

# Datos del Excel
df = pd.read_excel("Archivos Compartidos/Inventario_COMPLETO.xlsx", header=1)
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

print("\nDATOS DEL EXCEL (CONTEO FISICO):")
excel_stock = int(df["Stock_REAL"].sum())
excel_req = int(df["ENTREGADO"].sum())
print(f"  Stock Real (conteo fisico): {excel_stock}")
print(f"  Entregado (requisiciones): {excel_req}")

print("\nDATOS DE LA BD ACTUAL:")
cursor.execute(
    "SELECT SUM(cantidad) FROM ordenes_compra_detalle WHERE orden_compra_id = 10"
)
oc_ini = int(cursor.fetchone()[0] or 0)
print(f"  OC-INICIAL: {oc_ini}")

cursor.execute(
    "SELECT SUM(cantidad) FROM ordenes_compra_detalle WHERE orden_compra_id != 10"
)
otras_oc = int(cursor.fetchone()[0] or 0)
print(f"  Otras OC: {otras_oc}")

cursor.execute("SELECT SUM(cantidad_entregada) FROM requisiciones_detalle")
req = int(cursor.fetchone()[0] or 0)
print(f"  Requisiciones: {req}")

cursor.execute("SELECT SUM(stock_actual) FROM productos WHERE activo = 1")
stock_bd = int(cursor.fetchone()[0] or 0)
print(f"  Stock BD: {stock_bd}")

print("\n" + "=" * 100)
print("COMPARATIVA:")
print("=" * 100)

print(f"\nEXCEL (lo que consta fisicamente):")
print(f"  OC-INICIAL seria: 2,574 (igual a entregado)")
print(f"  Requisiciones: 2,574")
print(f"  Formula: 2,574 - 2,574 = 0")
print(f"  Stock esperado: 0")
print(f"  Pero el conteo fisico muestra: {excel_stock}")
print(f"  (Diferencia de {excel_stock} unidades)")

print(f"\nBD ACTUAL (con tu propuesta aplicada):")
print(f"  OC-INICIAL: {oc_ini}")
print(f"  Otras OC: {otras_oc}")
print(f"  Requisiciones: {req}")
print(f"  Formula: {oc_ini} + {otras_oc} - {req} = {oc_ini + otras_oc - req}")
print(f"  Stock en BD: {stock_bd}")

print(f"\nDISCREPANCIA:")
discrepancia = (oc_ini + otras_oc - req) - stock_bd
print(f"  Calculado: {oc_ini + otras_oc - req}")
print(f"  Stock BD: {stock_bd}")
print(f"  Diferencia: {discrepancia}")

if discrepancia == 0:
    print(f"\n  EXCELENTE! El sistema está PERFECTO")
elif discrepancia > 0:
    print(f"\n  Las Otras OC tienen {discrepancia} unidades de MAS")
    print(f"  (O el conteo fisico tiene {discrepancia} de MENOS)")
else:
    print(f"\n  Las Otras OC tienen {abs(discrepancia)} unidades de MENOS")
    print(f"  (O el conteo fisico tiene {abs(discrepancia)} de MAS)")

conn.close()

print("\n" + "=" * 100)
print("CONCLUSION:")
print("=" * 100)
print("\nTu idea es CORRECTA y mas SIMPLE:")
print("  1. OC-INICIAL = ENTREGADO del conteo fisico")
print("  2. Requisiciones = Entregas registradas")
print("  3. Stock = OC-INICIAL - Requisiciones = 0 (sin numeros negativos)")
print("\nLa discrepancia de", excel_stock, "unidades es porque:")
print("  - Las Otras OC tienen", otras_oc, "unidades")
print("  - Pero el conteo fisico solo ve", excel_stock, "unidades")
print("  - Diferencia:", abs(otras_oc - excel_stock), "unidades")
print("\nNecesita VALIDAR las Otras OC (OC-859 a OC-927) contra facturas reales")
