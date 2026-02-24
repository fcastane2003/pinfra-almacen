import sqlite3


def conectar_db():
    return sqlite3.connect("instance/almacen_pinfra.db")


def recalcular_stocks_correcto():
    """Recalcular y actualizar stock_actual para todos los productos INCLUYENDO inventario inicial"""

    conn = conectar_db()
    cursor = conn.cursor()

    # Obtener todos los productos
    cursor.execute("SELECT id, sku, nombre FROM productos WHERE activo = 1")
    productos = cursor.fetchall()

    print("=== RECALCULANDO STOCKS CORRECTAMENTE ===")
    print("SKU\t\tNombre\t\t\t\tInv Inicial\tStock Anterior\tStock Nuevo")
    print("-" * 100)

    actualizados = 0

    for producto_id, sku, nombre in productos:
        # Obtener inventario inicial
        cursor.execute(
            """
            SELECT COALESCE(SUM(cantidad), 0)
            FROM movimientos_inventario
            WHERE producto_id = ? AND tipo = 'INVENTARIO_INICIAL'
        """,
            (producto_id,),
        )

        inventario_inicial = cursor.fetchone()[0]

        # Calcular movimientos de entrada/salida (excluyendo inventario inicial)
        cursor.execute(
            """
            SELECT COALESCE(SUM(
                CASE
                    WHEN tipo = 'ENTRADA' THEN cantidad
                    WHEN tipo = 'SALIDA' THEN -cantidad
                    ELSE 0
                END
            ), 0)
            FROM movimientos_inventario
            WHERE producto_id = ? AND tipo != 'INVENTARIO_INICIAL'
        """,
            (producto_id,),
        )

        movimientos = cursor.fetchone()[0]

        # Stock correcto = Inventario Inicial + Movimientos
        stock_correcto = inventario_inicial + movimientos

        # Obtener stock actual
        cursor.execute(
            "SELECT stock_actual FROM productos WHERE id = ?", (producto_id,)
        )
        stock_actual = cursor.fetchone()[0]

        # Actualizar si hay diferencia
        if stock_actual != stock_correcto:
            cursor.execute(
                "UPDATE productos SET stock_actual = ? WHERE id = ?",
                (stock_correcto, producto_id),
            )
            actualizados += 1
            print(
                f"{sku}\t{nombre[:25]}\t{inventario_inicial}\t\t{stock_actual}\t\t{stock_correcto}"
            )

    conn.commit()
    conn.close()

    print(f"\n=== RESUMEN ===")
    print(f"Productos actualizados: {actualizados}")
    print("✅ Stocks recalculados correctamente incluyendo inventario inicial")


if __name__ == "__main__":
    recalcular_stocks_correcto()
