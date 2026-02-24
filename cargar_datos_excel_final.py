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
print("CARGANDO DATOS DEL CONTEO FISICO AL SISTEMA")
print("=" * 100)

print("\n[PASO 1] Actualizar OC-INICIAL con datos del Excel")
print("         OC-INICIAL = ENTREGADO (del conteo fisico)")

# Primero, borrar OC-INICIAL (ID=10)
cursor.execute("DELETE FROM ordenes_compra_detalle WHERE orden_compra_id = 10")
print("  ✓ Borrado OC-INICIAL antiguo")

# Cargar datos del Excel
total_oc = 0
productos_actualizados = 0

for idx, row in df.iterrows():
    sku = row["SKU"]
    entregado = int(row["ENTREGADO"]) if pd.notna(row["ENTREGADO"]) else 0
    stock_real = int(row["Stock_REAL"]) if pd.notna(row["Stock_REAL"]) else 0

    # Obtener producto_id y costo_unitario
    cursor.execute("SELECT id, costo_unitario FROM productos WHERE sku = ?", (sku,))
    result = cursor.fetchone()
    if not result:
        print(f"  ⚠ {sku} no encontrado en BD")
        continue

    prod_id, costo_unit = result

    # Insertar OC-INICIAL con ENTREGADO del Excel
    if entregado > 0:
        cursor.execute(
            """
            INSERT INTO ordenes_compra_detalle (orden_compra_id, producto_id, cantidad, costo_unitario, creado_en, actualizado_en)
            VALUES (10, ?, ?, ?, datetime('now'), datetime('now'))
        """,
            (prod_id, entregado, costo_unit),
        )

        total_oc += entregado
        productos_actualizados += 1

print(f"  ✓ {productos_actualizados} productos con OC-INICIAL cargados")
print(f"  ✓ Total OC-INICIAL: {total_oc} unidades")

print("\n[PASO 2] Actualizar Stock de Productos con conteo físico del Excel")

# Actualizar stock_actual de cada producto
productos_stock_actualizado = 0
for idx, row in df.iterrows():
    sku = row["SKU"]
    stock_real = int(row["Stock_REAL"]) if pd.notna(row["Stock_REAL"]) else 0

    cursor.execute(
        "UPDATE productos SET stock_actual = ? WHERE sku = ?", (stock_real, sku)
    )
    productos_stock_actualizado += 1

print(f"  ✓ {productos_stock_actualizado} productos con stock actualizado")

# Confirmar cambios
conn.commit()

print("\n[PASO 3] Verificación Final")

# Obtener totales
cursor.execute(
    "SELECT SUM(cantidad) FROM ordenes_compra_detalle WHERE orden_compra_id = 10"
)
oc_ini = int(cursor.fetchone()[0] or 0)

cursor.execute(
    "SELECT SUM(cantidad) FROM ordenes_compra_detalle WHERE orden_compra_id != 10"
)
otras_oc = int(cursor.fetchone()[0] or 0)

cursor.execute("SELECT SUM(cantidad_entregada) FROM requisiciones_detalle")
requisiciones = int(cursor.fetchone()[0] or 0)

cursor.execute("SELECT SUM(stock_actual) FROM productos WHERE activo = 1")
stock_total = int(cursor.fetchone()[0] or 0)

print(f"\n  DATOS CARGADOS:")
print(f"    OC-INICIAL: {oc_ini} unidades")
print(f"    Otras OC: {otras_oc} unidades")
print(f"    Requisiciones: {requisiciones} unidades")
print(f"    Stock Total: {stock_total} unidades")

print(f"\n  VERIFICACION (Conteo fisico del Excel):")
excel_stock_total = int(df["Stock_REAL"].sum())
excel_req_total = int(df["ENTREGADO"].sum())
print(f"    Stock Excel: {excel_stock_total} unidades")
print(f"    Entregado Excel: {excel_req_total} unidades")

print(f"\n  ✓ Stock del sistema = Stock del Excel: {stock_total == excel_stock_total}")

conn.close()

print("\n" + "=" * 100)
print("[COMPLETADO] Datos cargados correctamente!")
print("=" * 100)
print(
    "\nAhora puedes ver el inventario en la interfaz web con los datos reales del conteo fisico"
)
