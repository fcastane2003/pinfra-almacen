import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

productos_afectados = [
    "PROD-012",
    "PROD-029",
    "PROD-030",
    "PROD-031",
    "PROD-049",
    "PROD-073",
    "PROD-092",
    "PROD-093",
    "PROD-094",
    "PROD-095",
]

print("Recalculando stock_actual para productos afectados:")
for sku in productos_afectados:
    # Obtener producto_id
    cursor.execute("SELECT id FROM productos WHERE sku = ?", (sku,))
    prod_id = cursor.fetchone()[0]

    # Calcular nuevo stock
    cursor.execute(
        """
        SELECT
            COALESCE(SUM(CASE WHEN tipo = 'INVENTARIO_INICIAL' THEN cantidad ELSE 0 END), 0) +
            COALESCE(SUM(CASE WHEN tipo = 'ENTRADA' THEN cantidad ELSE 0 END), 0) -
            COALESCE(SUM(CASE WHEN tipo = 'SALIDA' THEN cantidad ELSE 0 END), 0)
        FROM movimientos_inventario
        WHERE producto_id = ?
    """,
        (prod_id,),
    )

    nuevo_stock = cursor.fetchone()[0]

    # Actualizar
    cursor.execute(
        "UPDATE productos SET stock_actual = ? WHERE sku = ?", (nuevo_stock, sku)
    )

    print(f"{sku}: {nuevo_stock}")

conn.commit()
conn.close()
print("Stock actualizado para todos los productos afectados.")
