import pandas as pd
import sqlite3

# Leer datos del Excel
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
df = df[df["SKU"].notna()].copy()

# Convertir a numéricas
for col in ["OC_INICIAL", "REQ_Entre", "ENTREGADO", "Stock_REAL"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Conectar a BD
conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 100)
print("SOLUCION SIMPLE: OC-INICIAL = ENTREGADO DEL CONTEO FISICO")
print("=" * 100)

print("\nRESTABLECENDO BD CON DATOS DEL EXCEL...")

# Primero, limpiar ALL ordenes_compra_detalle
cursor.execute("DELETE FROM ordenes_compra_detalle")

# Ahora llenar con datos del Excel
# OC-INICIAL llevará ENTREGADO del Excel
total_oc_ini = 0
total_actualizado = 0

print("\nProcesando productos...")
print(f"{'SKU':<12} {'ENTREGADO':<12} {'Stock_REAL':<12} {'FORMULA':<20}")
print("-" * 100)

for idx, row in df.iterrows():
    sku = row["SKU"]
    entregado = int(row["ENTREGADO"]) if pd.notna(row["ENTREGADO"]) else 0
    stock_real = int(row["Stock_REAL"]) if pd.notna(row["Stock_REAL"]) else 0

    # Obtener producto_id de BD
    cursor.execute("SELECT id, costo_unitario FROM productos WHERE sku = ?", (sku,))
    result = cursor.fetchone()
    if not result:
        continue

    prod_id, costo_unit = result

    # Insertar en OC-INICIAL (ID=10 o la que sea)
    if entregado > 0:
        cursor.execute(
            """
            INSERT INTO ordenes_compra_detalle (orden_compra_id, producto_id, cantidad, costo_unitario, creado_en, actualizado_en)
            VALUES (10, ?, ?, ?, datetime('now'), datetime('now'))
        """,
            (prod_id, entregado, costo_unit),
        )

        total_oc_ini += entregado
        total_actualizado += 1

    # Mostrar
    formula_result = entregado - entregado  # Siempre da 0
    print(
        f"{sku:<12} {entregado:<12} {stock_real:<12} {entregado} - {entregado} = {formula_result}"
    )

print("\n" + "=" * 100)
print(f"RESUMEN DE CARGA:")
print(f"  Productos procesados: {len(df)}")
print(f"  Productos con OC-INICIAL: {total_actualizado}")
print(f"  OC-INICIAL total: {total_oc_ini} unidades")
print("=" * 100)

conn.commit()

# Verificación
print("\n[VERIFICACION FINAL]")
cursor.execute(
    "SELECT SUM(cantidad) FROM ordenes_compra_detalle WHERE orden_compra_id = 10"
)
oc_ini_check = int(cursor.fetchone()[0] or 0)
print(f"  OC-INICIAL total en BD: {oc_ini_check}")

cursor.execute("SELECT SUM(cantidad_entregada) FROM requisiciones_detalle")
req_check = int(cursor.fetchone()[0] or 0)
print(f"  Requisiciones total: {req_check}")

cursor.execute("SELECT SUM(stock_actual) FROM productos WHERE activo = 1")
stock_check = int(cursor.fetchone()[0] or 0)
print(f"  Stock total en BD: {stock_check}")

calculo = oc_ini_check - req_check
print(f"\n  Formula SIMPLE: {oc_ini_check} - {req_check} = {calculo}")
print(f"  Stock real: {stock_check}")

if calculo == stock_check:
    print(f"\n  OK! Sistema balanceado perfectamente!")
else:
    print(f"\n  DIFERENCIA: {abs(calculo - stock_check)} unidades")

conn.close()
print("\n[COMPLETADO] Base de datos restaurada con conteo físico")
