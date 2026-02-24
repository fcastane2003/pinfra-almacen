import sqlite3


def actualizar_stock_actual():
    """Actualizar el campo stock_actual de todos los productos basado en movimientos calculados"""

    conn = sqlite3.connect("instance/almacen_pinfra.db")
    cursor = conn.cursor()

    print("=== ACTUALIZANDO STOCK_ACTUAL BASADO EN MOVIMIENTOS ===")

    # Obtener todos los productos activos
    cursor.execute("SELECT id, sku, nombre FROM productos WHERE activo = 1")
    productos = cursor.fetchall()

    print(f"Actualizando {len(productos)} productos...")

    actualizados = 0
    errores = 0

    for producto_id, sku, nombre in productos:
        try:
            # Calcular stock actual basado en movimientos: I + E - S
            cursor.execute(
                """
                SELECT
                    COALESCE(SUM(CASE WHEN tipo = 'INVENTARIO_INICIAL' THEN cantidad ELSE 0 END), 0) +
                    COALESCE(SUM(CASE WHEN tipo = 'ENTRADA' THEN cantidad ELSE 0 END), 0) -
                    COALESCE(SUM(CASE WHEN tipo = 'SALIDA' THEN cantidad ELSE 0 END), 0) as stock_calculado
                FROM movimientos_inventario
                WHERE producto_id = ?
            """,
                (producto_id,),
            )

            resultado = cursor.fetchone()
            stock_calculado = resultado[0] if resultado[0] is not None else 0

            # Actualizar el stock_actual
            cursor.execute(
                """
                UPDATE productos
                SET stock_actual = ?, actualizado_en = datetime('now')
                WHERE id = ?
            """,
                (stock_calculado, producto_id),
            )

            actualizados += 1

            # Mostrar algunos productos clave
            if sku in ["PROD-065", "PROD-008", "PROD-029", "PROD-047"]:
                print(f"  {sku} ({nombre[:30]}...): {stock_calculado}")

        except Exception as e:
            print(f"Error actualizando {sku}: {e}")
            errores += 1

    conn.commit()
    conn.close()

    print(f"\n✅ Actualización completada:")
    print(f"   Productos actualizados: {actualizados}")
    print(f"   Errores: {errores}")

    return actualizados, errores


if __name__ == "__main__":
    actualizar_stock_actual()
