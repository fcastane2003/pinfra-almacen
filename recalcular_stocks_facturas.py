import sqlite3


def conectar_db():
    return sqlite3.connect("instance/almacen_pinfra.db")


def recalcular_stocks_por_facturas():
    """Recalcular stock_actual usando la fórmula correcta: Inventario Inicial + Facturas - Requisiciones Entregadas"""

    conn = conectar_db()
    cursor = conn.cursor()

    # Obtener todos los productos
    cursor.execute("SELECT id, sku, nombre FROM productos WHERE activo = 1")
    productos = cursor.fetchall()

    print("=== RECALCULANDO STOCKS CON FÓRMULA CORRECTA ===")
    print("Fórmula: Inventario Inicial + Facturas - Requisiciones Entregadas")
    print("SKU\t\tNombre\t\t\t\tInv Inicial\tFacturas\tReq Entreg\tStock Nuevo")
    print("-" * 110)

    actualizados = 0

    for producto_id, sku, nombre in productos:
        # 1. Inventario Inicial
        cursor.execute(
            """
            SELECT COALESCE(SUM(cantidad), 0)
            FROM movimientos_inventario
            WHERE producto_id = ? AND tipo = 'INVENTARIO_INICIAL'
        """,
            (producto_id,),
        )
        inventario_inicial = cursor.fetchone()[0]

        # 2. Unidades en Facturas (ENTRADAS por facturas)
        cursor.execute(
            """
            SELECT COALESCE(SUM(cantidad), 0)
            FROM movimientos_inventario
            WHERE producto_id = ? AND referencia_tipo = 'factura' AND tipo = 'ENTRADA'
        """,
            (producto_id,),
        )
        unidades_facturas = cursor.fetchone()[0]

        # 3. Requisiciones Entregadas (SALIDAS)
        cursor.execute(
            """
            SELECT COALESCE(SUM(cantidad_entregada), 0)
            FROM requisiciones_detalle
            WHERE producto_id = ?
        """,
            (producto_id,),
        )
        requisiciones_entregadas = cursor.fetchone()[0]

        # 4. Stock correcto = Inventario Inicial + Facturas - Requisiciones Entregadas
        stock_correcto = (
            inventario_inicial + unidades_facturas - requisiciones_entregadas
        )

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
                f"{sku}\t{nombre[:25]}\t{inventario_inicial}\t\t{unidades_facturas}\t\t{requisiciones_entregadas}\t\t{stock_correcto}"
            )

    conn.commit()
    conn.close()

    print(f"\n=== RESUMEN ===")
    print(f"Productos actualizados: {actualizados}")
    print(
        "✅ Stocks recalculados con fórmula correcta: Inventario Inicial + Facturas - Requisiciones Entregadas"
    )


if __name__ == "__main__":
    recalcular_stocks_por_facturas()
