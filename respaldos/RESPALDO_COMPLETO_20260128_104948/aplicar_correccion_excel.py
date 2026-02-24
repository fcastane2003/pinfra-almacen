import pandas as pd
import sqlite3
from datetime import datetime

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
print("CORRECCION DE OC-INICIAL USANDO CONTEO FISICO DEL EXCEL")
print("=" * 100)

total_actualizadas = 0
total_productos = 0

# Obtener todos los productos
cursor.execute("SELECT id, sku, nombre FROM productos WHERE activo = 1 ORDER BY id")
productos = cursor.fetchall()

print(f"\nProcesando {len(productos)} productos...\n")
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

    # Obtener valores del Excel
    oc_inicial_nuevo = (
        int(excel_row["ENTREGADO"]) if pd.notna(excel_row["ENTREGADO"]) else 0
    )

    # Obtener OC_INICIAL actual de BD
    cursor.execute(
        """
        SELECT SUM(cantidad) FROM ordenes_compra_detalle 
        WHERE producto_id = ? AND orden_compra_id = 1
    """,
        (prod_id,),
    )
    oc_inicial_anterior = cursor.fetchone()[0] or 0
    oc_inicial_anterior = int(oc_inicial_anterior)

    # Verificar si necesita actualización
    if oc_inicial_anterior != oc_inicial_nuevo:
        # Actualizar en BD
        cursor.execute(
            """
            DELETE FROM ordenes_compra_detalle 
            WHERE producto_id = ? AND orden_compra_id = 1
        """,
            (prod_id,),
        )

        if oc_inicial_nuevo > 0:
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

    # Mostrar línea
    print(
        f"{sku:<12} {nombre[:40]:<40} {oc_inicial_anterior:<10} {oc_inicial_nuevo:<10} {estado:<20}"
    )

print("\n" + "=" * 100)
print(f"RESUMEN:")
print(f"  Total productos procesados: {total_productos}")
print(f"  Productos actualizados: {total_actualizadas}")
print(f"  Productos sin cambios: {total_productos - total_actualizadas}")
print("=" * 100)

# Confirmar cambios
conn.commit()

# Verificar balance
cursor.execute(
    """
    SELECT SUM(ocd.cantidad) FROM ordenes_compra_detalle ocd
    JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id
    WHERE oc.numero = 'OC-INICIAL'
"""
)
oc_ini_total = int(cursor.fetchone()[0] or 0)
print(f"\n[VERIFICACION]")
print(f"  OC-INICIAL total: {oc_ini_total} unidades")

# Obtener requisiciones totales
cursor.execute("SELECT SUM(cantidad_entregada) FROM requisiciones_detalle")
req_total = int(cursor.fetchone()[0] or 0)
print(f"  Requisiciones entregadas: {req_total} unidades")

# Obtener stock total
cursor.execute("SELECT SUM(stock_actual) FROM productos WHERE activo = 1")
stock_total = int(cursor.fetchone()[0] or 0)
print(f"  Stock actual total: {stock_total} unidades")

print(f"\n  Formula: {oc_ini_total} - {req_total} = {oc_ini_total - req_total}")
print(f"  Stock en BD: {stock_total}")

if oc_ini_total - req_total == stock_total:
    print("\n  RESULTADO: OK - Sistema balanceado!")
else:
    print(
        f"\n  RESULTADO: DIFERENCIA DE {abs((oc_ini_total - req_total) - stock_total)} unidades"
    )

conn.close()

print("\n[COMPLETADO] Correccion aplicada exitosamente")
