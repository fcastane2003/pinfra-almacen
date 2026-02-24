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
print("APLICACION CORRECTA DE TU PROPUESTA SIMPLE")
print("=" * 100)

print("\n[PASO 1] Restaurar OC-INICIAL correctamente")
print("         Usar OC-INICIAL = ENTREGADO del conteo fisico")

# Primero, borrar solo OC-INICIAL (ID=10), mantener Otras OC
cursor.execute("DELETE FROM ordenes_compra_detalle WHERE orden_compra_id = 10")
print("  ✓ Borrado OC-INICIAL existente")

# Ahora llenar con datos del Excel
total_oc_ini = 0
total_productos = 0

print("\nProcesando productos...")

for idx, row in df.iterrows():
    sku = row["SKU"]
    entregado = int(row["ENTREGADO"]) if pd.notna(row["ENTREGADO"]) else 0

    # Obtener producto_id de BD
    cursor.execute("SELECT id, costo_unitario FROM productos WHERE sku = ?", (sku,))
    result = cursor.fetchone()
    if not result:
        continue

    prod_id, costo_unit = result
    total_productos += 1

    # Insertar en OC-INICIAL (ID=10)
    if entregado > 0:
        cursor.execute(
            """
            INSERT INTO ordenes_compra_detalle (orden_compra_id, producto_id, cantidad, costo_unitario, creado_en, actualizado_en)
            VALUES (10, ?, ?, ?, datetime('now'), datetime('now'))
        """,
            (prod_id, entregado, costo_unit),
        )

        total_oc_ini += entregado

print(f"  ✓ {total_productos} productos procesados")
print(f"  ✓ {total_oc_ini} unidades en OC-INICIAL")

conn.commit()

print("\n[PASO 2] Verificación")

# Verificar TODAS las OC en el sistema
cursor.execute(
    """
    SELECT oc.id, oc.numero, SUM(ocd.cantidad) as cant
    FROM ordenes_compra oc
    LEFT JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
    GROUP BY oc.id
    ORDER BY oc.id
"""
)
ordenes = cursor.fetchall()

print("\n  Ordenes de Compra en BD:")
for oc_id, numero, cant in ordenes:
    cant = int(cant) if cant else 0
    if cant > 0:
        print(f"    ID={oc_id:<2} {numero:<15} = {cant:>6} unidades")

# Totales
cursor.execute(
    "SELECT SUM(cantidad) FROM ordenes_compra_detalle WHERE orden_compra_id = 10"
)
oc_ini_total = int(cursor.fetchone()[0] or 0)

cursor.execute(
    "SELECT SUM(cantidad) FROM ordenes_compra_detalle WHERE orden_compra_id != 10"
)
otras_oc_total = int(cursor.fetchone()[0] or 0)

cursor.execute("SELECT SUM(cantidad_entregada) FROM requisiciones_detalle")
req_total = int(cursor.fetchone()[0] or 0)

cursor.execute("SELECT SUM(stock_actual) FROM productos WHERE activo = 1")
stock_total = int(cursor.fetchone()[0] or 0)

print("\n" + "=" * 100)
print("[RESULTADO]")
print("=" * 100)

print(f"\nFormula: OC-INICIAL + Otras OC - Requisiciones = Stock")
print(
    f"         {oc_ini_total:>6} + {otras_oc_total:>6} - {req_total:>6} = {oc_ini_total + otras_oc_total - req_total:>6}"
)
print(f"         Stock en BD: {stock_total:>6}")

diferencia = (oc_ini_total + otras_oc_total - req_total) - stock_total

if diferencia == 0:
    print(f"\n  OK! Sistema PERFECTO!")
else:
    print(f"\n  Diferencia: {abs(diferencia)} unidades")
    if diferencia > 0:
        print(
            f"  (Las Otras OC tienen {diferencia} mas, o conteo tiene {diferencia} menos)"
        )
    else:
        print(
            f"  (Las Otras OC tienen {abs(diferencia)} menos, o conteo tiene {abs(diferencia)} mas)"
        )

conn.close()
print("\n[COMPLETADO] Tu propuesta simple aplicada correctamente!")
