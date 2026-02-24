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
numeric_cols = ["OC_INICIAL", "REQ_Entre", "ENTREGADO", "Stock_REAL"]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Conectar a la BD
conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 100)
print("CORRECCION DE OC-INICIAL USANDO FORMULA INVERSA CON CONTEO FISICO")
print("=" * 100)

# Obtener todas las Otras OC
cursor.execute(
    """
    SELECT SUM(cantidad) FROM ordenes_compra_detalle
    WHERE orden_compra_id != 1
"""
)
otras_oc_total = int(cursor.fetchone()[0] or 0)

print(f"\nDatos del sistema:")
print(f"  Otras OC total (OC-859 a OC-927): {otras_oc_total} unidades")

total_actualizadas = 0
total_productos = 0

# Obtener todos los productos
cursor.execute("SELECT id, sku, nombre FROM productos WHERE activo = 1 ORDER BY id")
productos = cursor.fetchall()

print(f"\nProcesando {len(productos)} productos usando formula inversa...")
print(f"Formula: OC-INICIAL = Stock_Real + Requisiciones - Otras_OC\n")
print(f"{'SKU':<12} {'PRODUCTO':<40} {'OC_ANT':<10} {'OC_NUEVO':<10} {'ESTADO':<20}")
print("-" * 100)

for prod_id, sku, nombre in productos:
    total_productos += 1

    # Buscar en el Excel
    excel_row = df[df["SKU"] == sku]

    if excel_row.empty:
        print(f"{sku:<12} {nombre[:40]:<40} ERROR: No en Excel")
        continue

    excel_row = excel_row.iloc[0]

    # Obtener valores del Excel y del sistema
    stock_real_excel = (
        int(excel_row["Stock_REAL"]) if pd.notna(excel_row["Stock_REAL"]) else 0
    )

    # Obtener requisiciones del sistema para este producto
    cursor.execute(
        "SELECT COALESCE(SUM(cantidad_entregada), 0) FROM requisiciones_detalle WHERE producto_id = ?",
        (prod_id,),
    )
    requisiciones_producto = int(cursor.fetchone()[0])

    # Obtener Otras OC para este producto
    cursor.execute(
        "SELECT COALESCE(SUM(cantidad), 0) FROM ordenes_compra_detalle WHERE producto_id = ? AND orden_compra_id != 1",
        (prod_id,),
    )
    otras_oc_producto = int(cursor.fetchone()[0])

    # Calcular OC-INICIAL CORRECTO usando fórmula inversa
    # Stock = OC-INICIAL + Otras_OC - Requisiciones
    # OC-INICIAL = Stock + Requisiciones - Otras_OC
    oc_inicial_nuevo = stock_real_excel + requisiciones_producto - otras_oc_producto

    # Obtener OC_INICIAL actual
    cursor.execute(
        """
        SELECT COALESCE(SUM(cantidad), 0) FROM ordenes_compra_detalle 
        WHERE producto_id = ? AND orden_compra_id = 1
    """,
        (prod_id,),
    )
    oc_inicial_anterior = int(cursor.fetchone()[0])

    # Actualizar si es diferente
    if oc_inicial_anterior != oc_inicial_nuevo:
        cursor.execute(
            "DELETE FROM ordenes_compra_detalle WHERE producto_id = ? AND orden_compra_id = 1",
            (prod_id,),
        )

        if oc_inicial_nuevo != 0:
            cursor.execute(
                """
                INSERT INTO ordenes_compra_detalle (orden_compra_id, producto_id, cantidad, costo_unitario, creado_en, actualizado_en)
                SELECT 1, ?, ?, costo_unitario, datetime('now'), datetime('now') FROM productos WHERE id = ?
            """,
                (prod_id, oc_inicial_nuevo, prod_id),
            )

        total_actualizadas += 1
        estado = "ACTUALIZADA"
    else:
        estado = "Sin cambios"

    print(
        f"{sku:<12} {nombre[:40]:<40} {oc_inicial_anterior:<10} {oc_inicial_nuevo:<10} {estado:<20}"
    )

print("\n" + "=" * 100)
print(f"RESUMEN:")
print(f"  Total productos procesados: {total_productos}")
print(f"  Productos actualizados: {total_actualizadas}")
print(f"  Productos sin cambios: {total_productos - total_actualizadas}")

conn.commit()

# VERIFICACION
print("\n[VERIFICACION]")
cursor.execute(
    "SELECT SUM(cantidad) FROM ordenes_compra_detalle WHERE orden_compra_id = 1"
)
oc_ini_total = int(cursor.fetchone()[0] or 0)
print(f"  OC-INICIAL total: {oc_ini_total} unidades")

cursor.execute("SELECT SUM(cantidad_entregada) FROM requisiciones_detalle")
req_total = int(cursor.fetchone()[0] or 0)
print(f"  Requisiciones entregadas: {req_total} unidades")

cursor.execute(
    "SELECT SUM(cantidad) FROM ordenes_compra_detalle WHERE orden_compra_id != 1"
)
otras_oc_total_check = int(cursor.fetchone()[0] or 0)
print(f"  Otras OC total: {otras_oc_total_check} unidades")

cursor.execute("SELECT SUM(stock_actual) FROM productos WHERE activo = 1")
stock_total = int(cursor.fetchone()[0] or 0)
print(f"  Stock actual total: {stock_total} unidades")

calculo = oc_ini_total + otras_oc_total_check - req_total
print(f"\n  Formula: {oc_ini_total} + {otras_oc_total_check} - {req_total} = {calculo}")
print(f"  Stock en BD: {stock_total}")

if calculo == stock_total:
    print(f"\n  OK! Sistema balanceado perfectamente!")
else:
    print(f"\n  DIFERENCIA: {abs(calculo - stock_total)} unidades")

print("=" * 100)
conn.close()

print("\n[COMPLETADO] Correccion aplicada con formula inversa")
