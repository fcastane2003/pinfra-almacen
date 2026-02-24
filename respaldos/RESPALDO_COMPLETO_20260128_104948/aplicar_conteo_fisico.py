import pandas as pd
import sqlite3
from decimal import Decimal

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

print("=" * 120)
print("CORRECCION DE OC-INICIAL USANDO CONTEO FÍSICO DEL EXCEL")
print("=" * 120)

# Obtener todos los productos
cursor.execute("SELECT id, sku, nombre FROM productos WHERE activo = 1 ORDER BY id")
productos = cursor.fetchall()

correcciones = []
total_actualizadas = 0
total_productos = 0

print(f"\nProcesando {len(productos)} productos...\n")

# Header
print(
    f"{'SKU':<12} {'PRODUCTO':<40} {'OC_INI_ANTERIOR':<18} {'OC_INI_NUEVO':<18} {'ENTREGADO':<12} {'STOCK_REAL':<12} {'ESTADO':<15}"
)
print("-" * 120)

for prod_id, sku, nombre in productos:
    total_productos += 1

    # Buscar en el Excel
    excel_row = df[df["SKU"] == sku]

    if excel_row.empty:
        print(f"{sku:<12} {nombre:<40} ERROR: No encontrado en Excel")
        continue

    excel_row = excel_row.iloc[0]

    # Obtener valores del Excel
    oc_inicial_nuevo = (
        int(excel_row["ENTREGADO"]) if pd.notna(excel_row["ENTREGADO"]) else 0
    )
    entregado_excel = (
        int(excel_row["ENTREGADO"]) if pd.notna(excel_row["ENTREGADO"]) else 0
    )
    stock_real_excel = (
        int(excel_row["Stock_REAL"]) if pd.notna(excel_row["Stock_REAL"]) else 0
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

    # Verificar si necesita actualización
    if int(oc_inicial_anterior) != oc_inicial_nuevo:
        correcciones.append(
            {
                "sku": sku,
                "nombre": nombre,
                "producto_id": prod_id,
                "oc_anterior": int(oc_inicial_anterior),
                "oc_nuevo": oc_inicial_nuevo,
                "entregado": entregado_excel,
                "stock_real": stock_real_excel,
            }
        )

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
        estado = "✓ ACTUALIZADA"
    else:
        estado = "✓ Sin cambios"

    # Mostrar línea
    print(
        f"{sku:<12} {nombre[:40]:<40} {int(oc_inicial_anterior):<18} {oc_inicial_nuevo:<18} {entregado_excel:<12} {stock_real_excel:<12} {estado:<15}"
    )

print("\n" + "=" * 120)
print(f"RESUMEN:")
print(f"  Total productos procesados: {total_productos}")
print(f"  Productos actualizados: {total_actualizadas}")
print(f"  Productos sin cambios: {total_productos - total_actualizadas}")
print("=" * 120)

# Confirmar cambios
conn.commit()

# Verificar balance
cursor.execute(
    """
    SELECT 
        SUM(ocd.cantidad) as oc_inicial,
        (SELECT COUNT(*) FROM ordenes_compra WHERE numero != 'OC-INICIAL') as otras_oc_count
    FROM ordenes_compra_detalle ocd
    JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id
    WHERE oc.numero = 'OC-INICIAL'
"""
)
result = cursor.fetchone()
print(f"\n✓ OC-INICIAL total: {int(result[0]) if result[0] else 0} unidades")

# Obtener requisiciones totales
cursor.execute("SELECT SUM(cantidad_entregada) FROM requisiciones_detalle")
req_total = cursor.fetchone()[0] or 0
print(f"✓ Requisiciones entregadas total: {int(req_total)} unidades")

# Obtener stock total
cursor.execute("SELECT SUM(stock_actual) FROM productos WHERE activo = 1")
stock_total = cursor.fetchone()[0] or 0
print(f"✓ Stock actual total en BD: {stock_total} unidades")

conn.close()

print("\n✓ CORRECCIÓN COMPLETADA EXITOSAMENTE")
