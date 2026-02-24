import sqlite3


def corregir_todos_los_balances():
    """Corrige todos los balances inconsistentes"""

    conn = sqlite3.connect("instance/almacen_pinfra.db")
    cursor = conn.cursor()

    print("=== CORRECCIÓN DEFINITIVA DE TODOS LOS BALANCES ===")

    # Obtener productos con balances inconsistentes
    cursor.execute(
        """
    SELECT
        p.id,
        p.nombre,
        p.stock_actual,
        COALESCE(SUM(CASE WHEN mi.tipo = 'INVENTARIO_INICIAL' THEN mi.cantidad ELSE 0 END), 0) +
        COALESCE(SUM(CASE WHEN mi.tipo = 'ENTRADA' THEN mi.cantidad ELSE 0 END), 0) -
        COALESCE(SUM(CASE WHEN mi.tipo = 'SALIDA' THEN mi.cantidad ELSE 0 END), 0) as balance_calculado
    FROM productos p
    LEFT JOIN movimientos_inventario mi ON p.id = mi.producto_id
    GROUP BY p.id, p.nombre, p.stock_actual
    HAVING ABS(p.stock_actual - (
        COALESCE(SUM(CASE WHEN mi.tipo = 'INVENTARIO_INICIAL' THEN mi.cantidad ELSE 0 END), 0) +
        COALESCE(SUM(CASE WHEN mi.tipo = 'ENTRADA' THEN mi.cantidad ELSE 0 END), 0) -
        COALESCE(SUM(CASE WHEN mi.tipo = 'SALIDA' THEN mi.cantidad ELSE 0 END), 0)
    )) > 0.01
    ORDER BY ABS(p.stock_actual - (
        COALESCE(SUM(CASE WHEN mi.tipo = 'INVENTARIO_INICIAL' THEN mi.cantidad ELSE 0 END), 0) +
        COALESCE(SUM(CASE WHEN mi.tipo = 'ENTRADA' THEN mi.cantidad ELSE 0 END), 0) -
        COALESCE(SUM(CASE WHEN mi.tipo = 'SALIDA' THEN mi.cantidad ELSE 0 END), 0)
    )) DESC
    """
    )

    inconsistentes = cursor.fetchall()
    print(f"Productos con balances inconsistentes: {len(inconsistentes)}")

    # Corregir cada producto
    for prod in inconsistentes:
        prod_id, nombre, stock_actual, balance_calculado = prod
        print(
            f"Corregiendo {nombre} (ID: {prod_id}): {stock_actual} → {balance_calculado}"
        )

        # Actualizar el stock en la tabla productos
        cursor.execute(
            "UPDATE productos SET stock_actual = ? WHERE id = ?",
            (balance_calculado, prod_id),
        )

    conn.commit()
    conn.close()

    print(f"\n✅ Corregidos {len(inconsistentes)} productos")
    return len(inconsistentes)


def verificar_correciones():
    """Verificar que ya no hay balances inconsistentes"""

    conn = sqlite3.connect("instance/almacen_pinfra.db")
    cursor = conn.cursor()

    cursor.execute(
        """
    SELECT COUNT(*) FROM (
        SELECT
            p.id,
            COALESCE(SUM(CASE WHEN mi.tipo = 'INVENTARIO_INICIAL' THEN mi.cantidad ELSE 0 END), 0) +
            COALESCE(SUM(CASE WHEN mi.tipo = 'ENTRADA' THEN mi.cantidad ELSE 0 END), 0) -
            COALESCE(SUM(CASE WHEN mi.tipo = 'SALIDA' THEN mi.cantidad ELSE 0 END), 0) as balance_calculado
        FROM productos p
        LEFT JOIN movimientos_inventario mi ON p.id = mi.producto_id
        GROUP BY p.id, p.nombre, p.stock_actual
        HAVING ABS(p.stock_actual - (
            COALESCE(SUM(CASE WHEN mi.tipo = 'INVENTARIO_INICIAL' THEN mi.cantidad ELSE 0 END), 0) +
            COALESCE(SUM(CASE WHEN mi.tipo = 'ENTRADA' THEN mi.cantidad ELSE 0 END), 0) -
            COALESCE(SUM(CASE WHEN mi.tipo = 'SALIDA' THEN mi.cantidad ELSE 0 END), 0)
        )) > 0.01
    )
    """
    )

    restantes = cursor.fetchone()[0]
    conn.close()

    print(f"\n=== VERIFICACIÓN FINAL ===")
    print(f"Productos con balances inconsistentes restantes: {restantes}")

    if restantes == 0:
        print("✅ ¡EXITO! Todos los balances son consistentes")
        return True
    else:
        print("⚠️  Aún quedan balances inconsistentes")
        return False


def main():
    print("=== CORRECCIÓN DEFINITIVA DE BALANCES ===")

    corregidos = corregir_todos_los_balances()
    exito = verificar_correciones()

    print("\n=== RESUMEN FINAL ===")
    print(f"Productos corregidos: {corregidos}")
    print(f"Corrección exitosa: {exito}")

    if exito:
        print("🎯 ¡SISTEMA COMPLETAMENTE SANO!")
    else:
        print("⚠️  CORRECCIÓN PARCIAL")


if __name__ == "__main__":
    main()
