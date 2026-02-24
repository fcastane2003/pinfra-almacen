import sqlite3


def conectar_db():
    return sqlite3.connect("instance/almacen_pinfra.db")


def recalcular_stocks():
    """Recalcular y actualizar stock_actual para todos los productos"""

    conn = conectar_db()
    cursor = conn.cursor()

    # Obtener todos los productos
    cursor.execute("SELECT id, sku, nombre FROM productos WHERE activo = 1")
    productos = cursor.fetchall()

    print("=== RECALCULANDO STOCKS ===")
    print("SKU\t\tNombre\t\t\tStock Anterior\tStock Nuevo")
    print("-" * 80)

    actualizados = 0

    for producto_id, sku, nombre in productos:
        # Calcular stock desde movimientos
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
            WHERE producto_id = ?
        """,
            (producto_id,),
        )

        stock_calculado = cursor.fetchone()[0]

        # Obtener stock actual
        cursor.execute(
            "SELECT stock_actual FROM productos WHERE id = ?", (producto_id,)
        )
        stock_actual = cursor.fetchone()[0]

        # Actualizar si hay diferencia
        if stock_actual != stock_calculado:
            cursor.execute(
                "UPDATE productos SET stock_actual = ? WHERE id = ?",
                (stock_calculado, producto_id),
            )
            actualizados += 1
            print(f"{sku}\t{nombre[:20]}\t{stock_actual}\t\t{stock_calculado}")

    conn.commit()
    conn.close()

    print(f"\n=== RESUMEN ===")
    print(f"Productos actualizados: {actualizados}")
    print("✅ Stocks recalculados y sincronizados")


if __name__ == "__main__":
    recalcular_stocks()
